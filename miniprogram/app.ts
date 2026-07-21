interface IAppOption {
    globalData: {
        apiBaseUrl: string;
    };
}

App<IAppOption>({
    globalData: {
        apiBaseUrl: "http://localhost:8000/api/v1",
    },
});
