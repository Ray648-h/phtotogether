interface ApiEnvelope<T> {
    data: T;
}

interface ApiErrorResponse {
    detail: string | {
        message: string;
        expectedBaseVersionId?: string | null;
    };
}

interface PresignResult {
    upload_url: string;
    upload_token: string;
    object_key: string;
    expires_in: number;
}

interface OriginalAssetInfo {
    id: string;
    object_key: string;
    mime: string;
    format: string;
    width: number;
    height: number;
    size_bytes: number;
    sha256: string;
    preview_url: string;
}

interface ProjectInfo {
    id: string;
    title: string;
    mode: string;
    status: string;
    original_asset: OriginalAssetInfo | null;
    preview_url: string | null;
    version_count: number;
    created_at: string;
}

interface VersionInfo {
    id: string;
    seq: number;
    note: string;
    status: string;
    preview_url: string | null;
    created_at: string;
}

interface ProjectDetail extends ProjectInfo {
    versions: VersionInfo[];
}

interface ExportResult {
    download_url: string;
    width: number;
    height: number;
    format: string;
    size_bytes: number;
    encoding_count: number;
    operation_count: number;
    original_sha256: string;
    original_mime: string;
    warnings: string[];
}
