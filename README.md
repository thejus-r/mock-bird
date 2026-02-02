# Mocking Bird
Fast TTS Generations with Event based architecture. The Project is structured in a uv workspace. Uses shared packages for share code between sub applications

## Subs APP

### 1. API Server
- Python FastAPI server with Mongo DB database.
- beanie and pydantic is used for Data Model and Data validation
- Events are sent through RabbitMQ with Pika library

### 2. TTS
- Uses latest Qwen3 TTS Models to generate text-to-audio, with support for Voice Design & Voice Selection
- Audio is generated asynchronously with asyncio 
- Events are sent through RabbitMQ with Pika library, and audio files are stored in S3 compatible object storage (minio)
