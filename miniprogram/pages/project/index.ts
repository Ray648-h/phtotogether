import { createExport, createVersion, getProject } from "../../api/projects";
import { formatFileSize, sha256Short } from "../../utils/format";

const API_BASE = "http://localhost:8000";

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
    projectId: "",

    data: {
        project: null as ProjectDetail | null,
        previewSrc: "",
        loading: true,
        versionSubmitting: false,
        exportLoading: false,
        error: "",
        sha256Short: "",
        sizeFormatted: "",
        exportInfo: null as ExportResult | null,
        asset: null as OriginalAssetInfo | null,
    },

    onLoad(options: { id: string }) {
        this.projectId = options.id;
        this.loadProject();
    },

    async loadProject() {
        this.setData({ loading: true, error: "" });
        try {
            const project = await getProject(this.projectId);
            const asset = project.original_asset;

            this.setData({
                project,
                previewSrc: API_BASE + (asset?.preview_url || ""),
                sha256Short: asset ? sha256Short(asset.sha256) : "",
                sizeFormatted: asset ? formatFileSize(asset.size_bytes) : "",
                asset,
                loading: false,
            });
        } catch (err: any) {
            this.setData({
                loading: false,
                error: getErrorMessage(err, "Load failed."),
            });
        }
    },

    getLatestVersionId(): string | null {
        const versions = this.data.project?.versions || [];
        return versions.length > 0 ? versions[versions.length - 1].id : null;
    },

    async onCreateDemoVersion() {
        if (!this.projectId || this.data.versionSubmitting) {
            return;
        }

        this.setData({ versionSubmitting: true, error: "" });
        try {
            const nextSeq = (this.data.project?.versions.length || 0) + 1;
            await createVersion(
                this.projectId,
                [
                    {
                        type: "text",
                        text: `Sprint 0 v${nextSeq}`,
                        x: 0.08,
                        y: 0.08,
                        font_size_ratio: 0.04,
                        color: "#FFFFFF",
                        rotation: 0,
                    },
                ],
                this.getLatestVersionId(),
                `Demo version ${nextSeq}`
            );
            wx.showToast({ title: "Version created", icon: "success" });
            await this.loadProject();
        } catch (err: any) {
            this.setData({ error: getErrorMessage(err, "Create version failed.") });
        } finally {
            this.setData({ versionSubmitting: false });
        }
    },

    async onExportTap(e: WechatMiniprogram.BaseEvent) {
        if (!this.projectId || this.data.exportLoading) {
            return;
        }

        const format = e.currentTarget.dataset.format as "PNG" | "JPEG" | "WEBP";
        this.setData({ exportLoading: true, error: "" });
        try {
            const exportInfo = await createExport(this.projectId, format, 92);
            this.setData({ exportInfo });
            wx.setClipboardData({ data: API_BASE + exportInfo.download_url });
            wx.showToast({ title: "Link copied", icon: "success" });
        } catch (err: any) {
            this.setData({ error: getErrorMessage(err, "Export failed.") });
        } finally {
            this.setData({ exportLoading: false });
        }
    },

    onCopySha256() {
        if (this.data.asset?.sha256) {
            wx.setClipboardData({ data: this.data.asset.sha256 });
        }
    },
});
