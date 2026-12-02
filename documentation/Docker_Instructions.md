To build, go to the project's root and ru
```bash
docker build --platform linux/amd64 -t ml-trainer:latest .
```

To run
```bash 
docker run --rm \
  -v "$(pwd)/results:/app/results" \
  ml-trainer:latest \
  10 /app/config/ppo/3DBall.yaml /app/env/3dBallLinux.x86_64
```
