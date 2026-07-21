import { chooseOriginalImage } from "../../utils/image";
import { createProject } from "../../api/projects";
import { fullUploadFlow } from "../../api/uploads";
import { formatFileSize } from "../../utils/format";

type PageStep = "select" | "preview" | "uploading" | "done" | "error";

function getErrorMessage(err: any, fallback: string): string {
    const detail = err?.data?.detail;
    if (typeof detail === "string") {
        return detail;
    }
    if (detail?.message) {
        return detail.message;
    }
    return fallback;
}

Page({
    data: {
        step: "select" as PageStep,
        imagePath: "",
        imageWidth: 0,
        imageHeight: 0,
        imageSize: 0,
        imageSizeLabel: "",
        fileName: "",
        mimeType: "image/jpeg",
        title: "",
        uploadProgress: "" as string,
        error: "",
        asset: null as OriginalAssetInfo | null,
        projectId: "",
    },

    async onChooseImage() {
        try {
            const info = await chooseOriginalImage();
            this.setData({
                step: "preview",
                imagePath: info.tempFilePath,
                imageWidth: info.width,
                imageHeight: info.height,
                imageSize: info.size,
                imageSizeLabel: formatFileSize(info.size),
                fileName: info.fileName,
                mimeType: info.mimeType,
                error: "",
            });
        } catch (err: any) {
            if (err?.errMsg?.includes("cancel")) return;
            this.setData({ error: "Choose image failed. Please try again." });
        }
    },

    onTitleInput(e: any) {
        this.setData({ title: e.detail.value });
    },

    async onStartUpload() {
        const { title, imagePath, fileName, mimeType } = this.data;
        if (!title.trim()) {
            wx.showToast({ title: "Enter a project title", icon: "none" });
            return;
        }

        this.setData({
            step: "uploading",
            uploadProgress: "Creating project...",
            error: "",
        });

        try {
            const project = await createProject(title.trim());
            this.setData({
                projectId: project.id,
                uploadProgress: "Requesting upload token...",
            });

            const asset = await fullUploadFlow(
                project.id,
                imagePath,
                fileName,
                mimeType,
                (step: string) => {
                    const labelMap: Record<string, string> = {
                        requesting_token: "Requesting upload token...",
                        uploading: "Uploading original image...",
                        confirming: "Confirming file metadata...",
                        complete: "Upload complete.",
                    };
                    this.setData({ uploadProgress: labelMap[step] || step });
                }
            );

            this.setData({ step: "done", asset });
            wx.navigateTo({ url: `/pages/project/index?id=${project.id}` });
        } catch (err: any) {
            this.setData({
                step: "error",
                error: getErrorMessage(err, "Upload failed. Please try again."),
            });
        }
    },

    onRetry() {
        this.setData({ step: "preview", error: "" });
    },

    onBackToSelect() {
        this.setData({ step: "select", imagePath: "", error: "" });
    },
});
