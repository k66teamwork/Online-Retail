import { DurableObject } from "cloudflare:workers";

interface Env {
  DASHBOARD: DurableObjectNamespace<Dashboard>;
}

const portNumber = 8501;

export class Dashboard extends DurableObject<Env> {
  private startup?: Promise<void>;

  private async waitUntilReady() {
    const container = this.ctx.container!;
    if (!container.running) {
      container.start({
        image: container.images.base,
        instance: "basic",
        enableInternet: false,
      });
    }
    await container.setInactivityTimeout(5 * 60 * 1000);
    const port = container.getTcpPort(portNumber);
    for (let attempt = 0; attempt < 100; attempt++) {
      try {
        const response = await port.fetch("http://container/_stcore/health", {
          signal: AbortSignal.timeout(1000),
        });
        await response.body?.cancel();
        if (response.ok) return;
      } catch {
        // Streamlit may still be starting.
      }
      await scheduler.wait(250);
    }
    throw new Error("Streamlit did not become ready");
  }

  async fetch(request: Request): Promise<Response> {
    if (!this.ctx.container!.running) this.startup = undefined;
    this.startup ??= this.waitUntilReady();
    try {
      await this.startup;
      const url = new URL(request.url);
      url.protocol = "http:";
      url.host = "container";
      // Preserve Streamlit's public Host and Origin for its WebSocket checks.
      const forward = new Request(url, request);
      forward.headers.set("host", new URL(request.url).host);
      return await this.ctx.container!.getTcpPort(portNumber).fetch(forward);
    } catch {
      this.startup = undefined;
      return new Response("Dashboard đang khởi động. Vui lòng tải lại trang.", {
        status: 503,
        headers: { "Retry-After": "5" },
      });
    }
  }
}

export default {
  fetch(request: Request, env: Env): Promise<Response> {
    return env.DASHBOARD.getByName("public-demo").fetch(request);
  },
};
