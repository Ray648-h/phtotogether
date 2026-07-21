const MAX_RETRIES = 3;
const RETRY_DELAY_MS = 1000;

function sleep(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
}

async function request<T>(url: string, options: {
    method?: "GET" | "POST" | "PUT" | "DELETE";
    data?: any;
    retries?: number;
} = {}): Promise<T> {
    let lastError: any;
    const retries = options.retries ?? 1;

    for (let attempt = 0; attempt < retries; attempt++) {
        try {
            const res = await new Promise<WechatMiniprogram.RequestSuccessCallbackResult>(
                (resolve, reject) => {
                    wx.request({
                        url: getApp<IAppOption>().globalData.apiBaseUrl + url,
                        method: options.method || "GET",
                        data: options.data,
                        header: { "Content-Type": "application/json" },
                        success: resolve,
                        fail: reject,
                    });
                }
            );

            if (res.statusCode >= 200 && res.statusCode < 300) {
                return res.data as T;
            }
            throw { code: res.statusCode, data: res.data };
        } catch (err: any) {
            lastError = err;
            if (attempt < retries - 1) {
                await sleep(RETRY_DELAY_MS * (attempt + 1));
            }
        }
    }
    throw lastError;
}

async function uploadFile(url: string, filePath: string): Promise<void> {
    return new Promise((resolve, reject) => {
        const task = wx.uploadFile({
            url: getApp<IAppOption>().globalData.apiBaseUrl + url,
            filePath,
            name: "file",
            success(res) {
                if (res.statusCode >= 200 && res.statusCode < 300) {
                    resolve();
                } else {
                    reject({ code: res.statusCode, data: res.data });
                }
            },
            fail: reject,
        });
        // task.onProgressUpdate for future use
    });
}

export { request, uploadFile, sleep };
