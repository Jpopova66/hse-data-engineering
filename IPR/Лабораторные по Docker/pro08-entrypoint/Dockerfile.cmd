FROM alpine:latest
WORKDIR /app
COPY --chmod=755 app.sh .
CMD ["./app.sh"]
