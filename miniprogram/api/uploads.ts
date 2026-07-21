import { request, uploadFile } from "./index";

async function requestPresign(
    projectId: string,
    filename: string,
    contentType: string
): Promise<PresignResult> {
    return request<PresignResult>(`/projects/${projectId}/uploads/presign`, {
        method: "POST",
        data: { filename, content_type: contentType },
    });
}

async function confirmUpload(
    projectId: string,
    objectKey: string
): Promise<OriginalAssetInfo> {
    return request<OriginalAssetInfo>(`/projects/${projectId}/uploads/confirm`, {
        method: "POST",
        data: { object_key: objectKey },
    });
}

async function fullUploadFlow(
    projectId: string,
    filePath: string,
    fileName: string,
    mimeType: string,
    onProgress: (step: string) => void
): Promise<OriginalAssetInfo> {
    onProgress("requesting_token");
    const presign = await requestPresign(projectId, fileName, mimeType);

    onProgress("uploading");
    await uploadFile(presign.upload_url, filePath);

    onProgress("confirming");
    const asset = await confirmUpload(projectId, presign.object_key);

    onProgress("complete");
    return asset;
}

export { requestPresign, confirmUpload, fullUploadFlow };
