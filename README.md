# Django Media Storage API

A secure Django-based REST API for uploading, storing, and managing images, audio, and video files with comprehensive security measures and access control.

## Features

- **Multi-media Support**: Upload and store images, audio, and video files
- **Security**: Authentication required for all operations, file type validation, size limits
- **Access Control**: Users can only access their own files or public files
- **File Management**: Upload, download, stream, list, and delete media files
- **Access Logging**: Track all file access for security and analytics
- **Admin Interface**: Full Django admin integration for file management
- **API Documentation**: RESTful API with comprehensive endpoints

## Supported File Types

### Images
- JPG, JPEG, PNG, GIF, WebP

### Audio
- MP3, WAV, OGG, M4A

### Videos
- MP4, AVI, MOV, WMV, FLV, WebM

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd media_for_n8n
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy and edit the .env file
   cp .env.example .env
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## Configuration

The application uses environment variables for configuration. Create a `.env` file with the following settings:

```env
DEBUG=True
SECRET_KEY=your-secret-key-change-this-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,testserver
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
MAX_FILE_SIZE=104857600
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,gif,webp
ALLOWED_AUDIO_TYPES=mp3,wav,ogg,m4a
ALLOWED_VIDEO_TYPES=mp4,avi,mov,wmv,flv,webm
```

## API Endpoints

### Authentication
All endpoints require authentication. Use Django's session authentication or basic authentication.

### Media Files

#### List Media Files
```
GET /api/media/
```
Returns all files the user has access to (own files + public files).

#### Upload File
```
POST /api/media/
Content-Type: multipart/form-data

{
    "file": <file>,
    "title": "File Title",
    "description": "Optional description",
    "is_public": false
}
```

#### Get File Details
```
GET /api/media/{id}/
```

#### Update File
```
PUT /api/media/{id}/
PATCH /api/media/{id}/
```

#### Delete File
```
DELETE /api/media/{id}/
```

#### Download File
```
GET /api/media/{id}/download/
```
Downloads the file with proper headers.

#### Stream File
```
GET /api/media/{id}/stream/
```
Streams the file (useful for audio/video).

#### My Files
```
GET /api/media/my_files/
```
Returns only the current user's files.

#### Public Files
```
GET /api/media/public_files/
```
Returns all public files.

#### Filter by Type
```
GET /api/media/by_type/?type=image
GET /api/media/by_type/?type=audio
GET /api/media/by_type/?type=video
```

### Access Logs (Admin Only)

#### List Access Logs
```
GET /api/logs/
```

#### Logs by Media File
```
GET /api/logs/by_media_file/?media_file_id={id}
```

## Security Features

1. **Authentication Required**: All endpoints require user authentication
2. **File Type Validation**: Only allowed file types can be uploaded
3. **File Size Limits**: Configurable maximum file size (default: 100MB)
4. **Access Control**: Users can only access their own files or public files
5. **Secure File Storage**: Files are stored with UUID names to prevent path traversal
6. **Access Logging**: All file access is logged for security monitoring
7. **CORS Protection**: Configurable CORS settings
8. **XSS Protection**: Security headers enabled

## File Storage

Files are organized in the following structure:
```
media/
├── images/
├── audio/
├── videos/
└── others/
```

Each file is stored with a UUID filename to prevent conflicts and security issues.

## Testing

Run the test suite:
```bash
python manage.py test media_storage
```

The test suite includes:
- File upload tests for all media types
- Authentication and authorization tests
- File access control tests
- Download and streaming tests
- Access logging tests

## Admin Interface

Access the Django admin interface at `/admin/` to:
- View and manage all media files
- Monitor access logs
- Manage users and permissions

## Production Deployment

For production deployment:

1. **Set DEBUG=False** in your environment variables
2. **Use a strong SECRET_KEY**
3. **Configure a production database** (PostgreSQL recommended)
4. **Set up proper file storage** (AWS S3, Google Cloud Storage, etc.)
5. **Configure HTTPS**
6. **Set up proper CORS settings**
7. **Use a production web server** (Gunicorn, uWSGI)
8. **Configure static and media file serving**

## API Usage Examples

### Python Requests Example
```python
import requests

# Upload a file
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    data = {
        'title': 'My Image',
        'description': 'A beautiful image',
        'is_public': False
    }
    response = requests.post(
        'http://localhost:8000/api/media/',
        files=files,
        data=data,
        auth=('username', 'password')
    )

# Download a file
response = requests.get(
    'http://localhost:8000/api/media/{id}/download/',
    auth=('username', 'password')
)
with open('downloaded_file.jpg', 'wb') as f:
    f.write(response.content)
```

### JavaScript/Fetch Example
```javascript
// Upload a file
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('title', 'My File');
formData.append('is_public', 'false');

fetch('/api/media/', {
    method: 'POST',
    body: formData,
    credentials: 'include'
})
.then(response => response.json())
.then(data => console.log(data));

// Download a file
fetch('/api/media/{id}/download/', {
    credentials: 'include'
})
.then(response => response.blob())
.then(blob => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'filename';
    a.click();
});
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details. 