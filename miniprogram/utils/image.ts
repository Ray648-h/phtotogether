function chooseOriginalImage(): Promise<{
    tempFilePath: string;
    fileName: string;
    size: number;
    width: number;
    height: number;
    mimeType: string;
}> {
    return new Promise((resolve, reject) => {
        wx.chooseImage({
            count: 1,
            sizeType: ["original"],
            sourceType: ["album"],
            success(res) {
                const tempFilePath = res.tempFiles[0].tempFilePath || res.tempFilePaths[0];
                const fileSize = res.tempFiles[0].size || 0;

                wx.getImageInfo({
                    src: tempFilePath,
                    success(info) {
                        const fileName = tempFilePath.split("/").pop() || "photo.jpg";
                        const ext = fileName.split(".").pop()?.toLowerCase() || "jpg";
                        const mimeMap: Record<string, string> = {
                            jpg: "image/jpeg",
                            jpeg: "image/jpeg",
                            png: "image/png",
                            webp: "image/webp",
                        };
                        resolve({
                            tempFilePath,
                            fileName,
                            size: fileSize,
                            width: info.width,
                            height: info.height,
                            mimeType: mimeMap[ext] || "image/jpeg",
                        });
                    },
                    fail: reject,
                });
            },
            fail: reject,
        });
    });
}

export { chooseOriginalImage };
