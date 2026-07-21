import { request } from "./index";

async function createProject(title: string, mode: string = "free"): Promise<ProjectInfo> {
    return request<ProjectInfo>("/projects", {
        method: "POST",
        data: { title, mode },
    });
}

async function getProject(id: string): Promise<ProjectDetail> {
    return request<ProjectDetail>(`/projects/${id}`);
}

async function listProjects(skip: number = 0, limit: number = 20): Promise<ProjectInfo[]> {
    return request<ProjectInfo[]>(`/projects?skip=${skip}&limit=${limit}`);
}

async function createVersion(
    projectId: string,
    operations: Operation[],
    baseVersionId?: string | null,
    note?: string
): Promise<VersionInfo> {
    return request<VersionInfo>(`/projects/${projectId}/versions`, {
        method: "POST",
        data: {
            baseVersionId: baseVersionId ?? null,
            operations,
            note: note || "",
        },
    });
}

async function listVersions(projectId: string): Promise<VersionInfo[]> {
    return request<VersionInfo[]>(`/projects/${projectId}/versions`);
}

async function createExport(
    projectId: string,
    format: "PNG" | "JPEG" | "WEBP",
    jpegQuality: number = 92
): Promise<ExportResult> {
    return request<ExportResult>(`/projects/${projectId}/exports`, {
        method: "POST",
        data: { format, jpegQuality },
    });
}

export { createProject, getProject, listProjects, createVersion, listVersions, createExport };
