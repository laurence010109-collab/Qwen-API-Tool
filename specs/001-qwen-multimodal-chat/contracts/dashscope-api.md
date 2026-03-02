# API Contract: DashScope Qwen-Omni (OpenAI-Compatible)

This application acts as a **client** of the DashScope API. This
contract documents the expected request/response format for integration.

## Endpoint

```
POST https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
Authorization: Bearer {DASHSCOPE_API_KEY}
Content-Type: application/json
```

## Common Request Parameters

```json
{
  "model": "qwen3-omni-flash",
  "stream": true,
  "stream_options": {"include_usage": true},
  "modalities": ["text"]
}
```

- `stream` MUST be `true` (model requirement)
- `modalities` set to `["text"]` for text-only output

## Request: Image + Text

```json
{
  "model": "qwen3-omni-flash",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "image_url",
          "image_url": {
            "url": "data:image/png;base64,{base64_data}"
          }
        },
        {
          "type": "text",
          "text": "Describe this image"
        }
      ]
    }
  ],
  "stream": true,
  "stream_options": {"include_usage": true},
  "modalities": ["text"]
}
```

**Constraints**: Image max 10MB, min 10x10px, aspect ratio ≤ 200:1.

## Request: Audio + Text

```json
{
  "model": "qwen3-omni-flash",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "input_audio",
          "input_audio": {
            "data": "{base64_encoded_audio_data}",
            "format": "mp3"
          }
        },
        {
          "type": "text",
          "text": "What is this audio about?"
        }
      ]
    }
  ],
  "stream": true,
  "stream_options": {"include_usage": true},
  "modalities": ["text"]
}
```

**Constraints**: Audio max 100MB, max 20 minutes. Formats: AMR, WAV,
3GP, AAC, MP3. The `format` field must match the actual file format.

## Request: Video File + Text

```json
{
  "model": "qwen3-omni-flash",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "video_url",
          "video_url": {
            "url": "data:;base64,{base64_data}"
          }
        },
        {
          "type": "text",
          "text": "Summarize this video"
        }
      ]
    }
  ],
  "stream": true,
  "stream_options": {"include_usage": true},
  "modalities": ["text"]
}
```

**Constraints**: Only one video per message. Max file size varies by
model version. Model can understand both visual and audio content in
the video file.

## Streaming Response Format

Each chunk is a Server-Sent Event with JSON payload:

```json
data: {
  "choices": [
    {
      "delta": {
        "content": "partial text..."
      },
      "finish_reason": null,
      "index": 0
    }
  ],
  "model": "qwen3-omni-flash",
  "object": "chat.completion.chunk"
}
```

**Terminal chunk** (stream end):

```json
data: {
  "choices": [
    {
      "delta": {"content": ""},
      "finish_reason": "stop",
      "index": 0
    }
  ]
}
```

**Usage chunk** (final, no choices):

```json
data: {
  "choices": [],
  "usage": {
    "prompt_tokens": 207,
    "completion_tokens": 103,
    "total_tokens": 310
  }
}
```

## Error Responses

| HTTP Status | Meaning | App Handling |
|-------------|---------|--------------|
| 400 | Bad request (invalid format, oversized file) | Display validation error |
| 401 | Invalid API key | Display configuration error |
| 429 | Rate limit exceeded | Display "please try again later" |
| 500+ | Server error | Display generic error |
| Timeout | No response within 30s | Display timeout message |

## Multi-Turn Conversation

For follow-up messages, include the full conversation history in
the `messages` array:

```json
{
  "messages": [
    {"role": "user", "content": [...]},
    {"role": "assistant", "content": "Previous response text"},
    {"role": "user", "content": [...]}
  ]
}
```

**Important**: Only include text in historical messages. Do not
re-send media from previous turns (wastes tokens and may exceed
context window). For previous user messages in the history, convert
to text-only format: `{"role": "user", "content": "[Image] <prompt>"}`.
