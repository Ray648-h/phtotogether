function formatFileSize(bytes: number): string {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / 1024 / 1024).toFixed(2) + " MB";
}

function sha256Short(sha: string): string {
    return sha.slice(0, 8) + "..." + sha.slice(-8);
}

export { formatFileSize, sha256Short };
