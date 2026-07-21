import { listProjects } from "../../api/projects";

Page({
    data: {
        projects: [] as ProjectInfo[],
        loading: true,
        empty: false,
        error: "",
    },

    onShow() {
        this.loadProjects();
    },

    onPullDownRefresh() {
        this.loadProjects().then(() => wx.stopPullDownRefresh());
    },

    async loadProjects() {
        this.setData({ loading: true, error: "" });
        try {
            const projects = await listProjects();
            this.setData({
                projects,
                empty: projects.length === 0,
                loading: false,
            });
        } catch (err: any) {
            this.setData({
                loading: false,
                error: err?.data?.detail || "加载失败，请下拉重试",
            });
        }
    },

    goToCreate() {
        wx.navigateTo({ url: "/pages/create/index" });
    },

    goToProject(e: any) {
        const id = e.currentTarget.dataset.id;
        wx.navigateTo({ url: `/pages/project/index?id=${id}` });
    },
});
