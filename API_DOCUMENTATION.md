# API Documentation

## Overview

The Media Storage API provides secure endpoints for uploading, managing, and accessing media files (images, audio, and videos). All endpoints require authentication and implement proper access control.

## Base URL

```
http://localhost:8000/api/
```

## Authentication

The API supports two authentication methods:

1. **Session Authentication** (recommended for web applications)
2. **Basic Authentication** (for API clients)

### Session Authentication
```bash
# Login first
curl -X POST http://localhost:8000/admin/login/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your_username&password=your_password"
```

### Basic Authentication
```bash
curl -H "Authorization: Basic $(echo -n 'username:password' | base64)" \
  http://localhost:8000/api/media/
```

## Endpoints

### 1. Media Files

#### List All Accessible Files
```http
GET /api/media/
```

**Response:**
```json
[
  {
    "id": "87231040-b64c-43f5-86c6-e55cf4caa8a0",
    "user": "testuser",
    "title": "My Image",
    "media_type": "image",
    "file_size_mb": 2.5,
    "uploaded_at": "2025-08-31T16:54:54.354245Z",
    "is_public": false,
    "file_url": "http://localhost:8000/media/images/b3a1217c-9418-4677-a9d7-418acf6dd069.jpg"
  }
]
```

#### Upload File
```http
POST /api/media/
Content-Type: multipart/form-data
```

**Request Body:**
```
file: [binary file data]
title: "My File Title"
description: "Optional description"
is_public: false
```

**Response:**
```json
{
  "id": "87231040-b64c-43f5-86c6-e55cf4caa8a0",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "",
    "last_name": ""
  },
  "title": "My File Title",
  "description": "Optional description",
  "file": "http://localhost:8000/media/images/b3a1217c-9418-4677-a9d7-418acf6dd069.jpg",
  "file_url": "http://localhost:8000/media/images/b3a1217c-9418-4677-a9d7-418acf6dd069.jpg",
  "media_type": "image",
  "file_size": 2621440,
  "file_size_mb": 2.5,
  "mime_type": "image/jpeg",
  "uploaded_at": "2025-08-31T16:54:54.354245Z",
  "updated_at": "2025-08-31T16:54:54.354363Z",
  "is_public": false
}
```

#### Get File Details
```http
GET /api/media/{id}/
```

**Response:**
```json
{
  "id": "87231040-b64c-43f5-86c6-e55cf4caa8a0",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "",
    "last_name": ""
  },
  "title": "My File Title",
  "description": "Optional description",
  "file": "http://localhost:8000/media/images/b3a1217c-9418-4677-a9d7-418acf6dd069.jpg",
  "file_url": "http://localhost:8000/media/images/b3a1217c-9418-4677-a9d7-418acf6dd069.jpg",
  "media_type": "image",
  "file_size": 2621440,
  "file_size_mb": 2.5,
  "mime_type": "image/jpeg",
  "uploaded_at": "2025-08-31T16:54:54.354245Z",
  "updated_at": "2025-08-31T16:54:54.354363Z",
  "is_public": false
}
```

#### Update File
```http
PUT /api/media/{id}/
PATCH /api/media/{id}/
Content-Type: multipart/form-data
```

**Request Body:**
```
title: "Updated Title"
description: "Updated description"
is_public: true
```

#### Delete File
```http
DELETE /api/media/{id}/
```

**Response:** `204 No Content`

#### Download File
```http
GET /api/media/{id}/download/
```

**Response:** File binary data with appropriate headers:
```
Content-Type: image/jpeg
Content-Disposition: attachment; filename="original_filename.jpg"
```

#### Stream File
```http
GET /api/media/{id}/stream/
```

**Response:** File binary data for streaming (audio/video):
```
Content-Type: video/mp4
Content-Disposition: inline; filename="video.mp4"
X-Accel-Buffering: no
```

#### My Files
```http
GET /api/media/my_files/
```

Returns only files owned by the current user.

#### Public Files
```http
GET /api/media/public_files/
```

Returns all public files accessible to any authenticated user.

#### Filter by Type
```http
GET /api/media/by_type/?type=image
GET /api/media/by_type/?type=audio
GET /api/media/by_type/?type=video
```

### 2. Access Logs (Admin Only)

#### List Access Logs
```http
GET /api/logs/
```

**Response:**
```json
[
  {
    "id": 1,
    "media_file": "My File Title",
    "user": {
      "id": 1,
      "username": "testuser",
      "email": "test@example.com",
      "first_name": "",
      "last_name": ""
    },
    "ip_address": "127.0.0.1",
    "user_agent": "Mozilla/5.0...",
    "accessed_at": "2025-08-31T16:54:54.354245Z",
    "access_type": "download"
  }
]
```

#### Logs by Media File
```http
GET /api/logs/by_media_file/?media_file_id={id}
```

## Error Responses

### 400 Bad Request
```json
{
  "file": [
    "File type 'txt' is not allowed. Allowed types: jpg, jpeg, png, gif, webp, mp3, wav, ogg, m4a, mp4, avi, mov, wmv, flv, webm"
  ]
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You don't have permission to access this file."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

### 413 Payload Too Large
```json
{
  "file": [
    "File size must be no more than 100 MB"
  ]
}
```

## File Upload Examples

### cURL Examples

#### Upload Image
```bash
curl -X POST http://localhost:8000/api/media/ \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)" \
  -F "file=@image.jpg" \
  -F "title=My Image" \
  -F "description=A beautiful image" \
  -F "is_public=false"
```

#### Upload Audio
```bash
curl -X POST http://localhost:8000/api/media/ \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)" \
  -F "file=@audio.mp3" \
  -F "title=My Audio" \
  -F "description=A music file" \
  -F "is_public=true"
```

#### Upload Video
```bash
curl -X POST http://localhost:8000/api/media/ \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)" \
  -F "file=@video.mp4" \
  -F "title=My Video" \
  -F "description=A video file" \
  -F "is_public=false"
```

### Python Examples

#### Upload File
```python
import requests

def upload_file(file_path, title, description="", is_public=False):
    url = "http://localhost:8000/api/media/"
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {
            'title': title,
            'description': description,
            'is_public': is_public
        }
        
        response = requests.post(
            url,
            files=files,
            data=data,
            auth=('username', 'password')
        )
        
        if response.status_code == 201:
            return response.json()
        else:
            raise Exception(f"Upload failed: {response.text}")

# Usage
file_info = upload_file(
    'image.jpg',
    'My Image',
    'A beautiful image',
    is_public=False
)
print(file_info)
```

#### Download File
```python
import requests

def download_file(file_id, output_path):
    url = f"http://localhost:8000/api/media/{file_id}/download/"
    
    response = requests.get(
        url,
        auth=('username', 'password'),
        stream=True
    )
    
    if response.status_code == 200:
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    else:
        raise Exception(f"Download failed: {response.text}")

# Usage
download_file('87231040-b64c-43f5-86c6-e55cf4caa8a0', 'downloaded_image.jpg')
```

### JavaScript Examples

#### Upload File
```javascript
async function uploadFile(file, title, description = '', isPublic = false) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    formData.append('description', description);
    formData.append('is_public', isPublic);

    const response = await fetch('/api/media/', {
        method: 'POST',
        body: formData,
        credentials: 'include'
    });

    if (response.ok) {
        return await response.json();
    } else {
        throw new Error(`Upload failed: ${response.statusText}`);
    }
}

// Usage
const fileInput = document.getElementById('fileInput');
const file = fileInput.files[0];

uploadFile(file, 'My File', 'Description', false)
    .then(fileInfo => console.log('Uploaded:', fileInfo))
    .catch(error => console.error('Error:', error));
```

#### Download File
```javascript
async function downloadFile(fileId, filename) {
    const response = await fetch(`/api/media/${fileId}/download/`, {
        credentials: 'include'
    });

    if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    } else {
        throw new Error(`Download failed: ${response.statusText}`);
    }
}

// Usage
downloadFile('87231040-b64c-43f5-86c6-e55cf4caa8a0', 'downloaded_file.jpg');
```

## Rate Limiting

Currently, the API does not implement rate limiting. For production use, consider implementing rate limiting using Django REST Framework's throttling classes.

## Pagination

The API currently returns all results without pagination. For large datasets, consider implementing pagination using Django REST Framework's pagination classes.

## CORS

CORS is configured to allow requests from specified origins. Update the `CORS_ALLOWED_ORIGINS` setting in your environment variables to include your frontend domain.

## Security Considerations

1. **File Validation**: All uploaded files are validated for type and size
2. **Access Control**: Users can only access their own files or public files
3. **Secure Storage**: Files are stored with UUID names to prevent path traversal
4. **Logging**: All file access is logged for security monitoring
5. **HTTPS**: Use HTTPS in production to encrypt all communications 