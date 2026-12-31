import { type APIResponse, type Request, test as base, type TestInfo } from '@playwright/test';

export { expect } from '@playwright/test';

// Playwright's JSON report leaves out console and network errors.
// These fixtures record them and attach them to the report when a test fails.
// Every test, passed or failed, also attaches a short list of its requests. That lets
// triage see whether a request that failed here worked in other tests.

type ApiClient = {
  get(path: string, headers?: Record<string, string>): Promise<APIResponse>;
  post(path: string, data: unknown): Promise<APIResponse>;
  delete(path: string): Promise<APIResponse>;
};

/** Describe what was sent without recording it, such as "zip: 4 digits". */
function shapeOf(value: unknown): string {
  if (typeof value !== 'string') return JSON.stringify(value) ?? 'nothing';
  if (value.trim() === '') return 'empty';
  if (/^\S+@\S+\.\S+$/.test(value)) return 'an email address';
  return `${value.length} ${/^\d+$/.test(value) ? 'digits' : 'characters'}`;
}

function describeRequest(status: number, data: unknown, headers: Record<string, string> = {}): string {
  const parts: string[] = [];
  if (data && typeof data === 'object') {
    parts.push(`fields sent: ${Object.entries(data).map(([name, value]) => `${name}: ${shapeOf(value)}`).join(', ')}`);
  }
  if (status === 401 || status === 403) {
    const sent = Object.keys(headers).some((name) => name.toLowerCase() === 'authorization');
    parts.push(sent ? 'a sign-in header was sent' : 'no sign-in header was sent');
  }
  return parts.length > 0 ? `\n  (${parts.join('; ')})` : '';
}

function bodyOf(request: Request): unknown {
  try {
    return request.postDataJSON();
  } catch {
    return undefined; // not JSON or a form
  }
}

async function attachRequests(testInfo: TestInfo, requests: string[]) {
  await testInfo.attach('requests', { body: requests.join('\n'), contentType: 'text/plain' });
}

async function attachIfFailed(testInfo: TestInfo, name: string, lines: string[]) {
  if (testInfo.status === testInfo.expectedStatus || lines.length === 0) return;
  await testInfo.attach(name, { body: lines.join('\n'), contentType: 'text/plain' });
}

export const test = base.extend<{ api: ApiClient }>({
  page: async ({ page }, use, testInfo) => {
    const consoleErrors: string[] = [];
    const networkErrors: string[] = [];
    const requests: string[] = [];

    page.on('console', (message) => {
      if (message.type() === 'error') consoleErrors.push(message.text());
    });
    page.on('pageerror', (error) => consoleErrors.push(`Uncaught ${error.name}: ${error.message}`));
    page.on('requestfailed', (request) => {
      networkErrors.push(`${request.method()} ${request.url()} failed: ${request.failure()?.errorText}`);
    });
    page.on('response', (response) => {
      const [request, status] = [response.request(), response.status()];
      requests.push(`${request.method()} ${response.url()} ${status}`);
      if (status >= 400) {
        const details = describeRequest(status, bodyOf(request), request.headers());
        networkErrors.push(`${request.method()} ${response.url()} returned ${status}${details}`);
      }
    });

    await use(page);
    await attachIfFailed(testInfo, 'console-errors', consoleErrors);
    await attachIfFailed(testInfo, 'network-errors', networkErrors);
    await attachRequests(testInfo, requests);
  },

  // Calls the store's API directly and records every call.
  api: async ({ request }, use, testInfo) => {
    const calls: string[] = [];
    const requests: string[] = [];

    async function send(method: string, path: string, options: { data?: unknown; headers?: Record<string, string> } = {}) {
      const response = await request.fetch(path, { method, ...options });
      const status = response.status();
      const details = describeRequest(status, options.data, options.headers);
      calls.push(`${method} ${path} returned ${status}: ${(await response.text()).slice(0, 500)}${details}`);
      requests.push(`${method} ${path} ${status}`);
      return response;
    }

    await use({
      get: (path, headers) => send('GET', path, { headers }),
      post: (path, data) => send('POST', path, { data }),
      delete: (path) => send('DELETE', path),
    });
    await attachIfFailed(testInfo, 'api-calls', calls);
    await attachRequests(testInfo, requests);
  },
});
