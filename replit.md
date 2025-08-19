# Overview

POLARIS AI is a comprehensive Korean-optimized AI assistant designed specifically for Korean students to help with academic tasks. The system provides a web-based platform where students can interact with multiple AI models (GPT-4o, GPT-4.1, o1-mini, o3-mini, Claude 3 Sonnet, Claude Sonnet 4, Grok-2, Grok-3, Grok-4) without requiring API keys, focusing on academic writing, research, and report generation. The platform includes advanced features like plagiarism checking, reliability scoring, comprehensive academic tools, web research capabilities, enhanced session management, and powerful administrative monitoring.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
The frontend uses a traditional server-rendered approach with Flask templates enhanced by JavaScript:
- **Template Engine**: Jinja2 templates for server-side rendering
- **UI Framework**: Bootstrap 5 for responsive design with custom CSS optimizations
- **Font System**: Noto Sans KR for Korean language optimization
- **JavaScript Architecture**: Modular class-based approach with separate files for chat, admin, tools, and main functionality
- **Theme Support**: CSS custom properties for light/dark theme switching
- **Real-time Features**: WebSocket-like functionality for chat interfaces and admin monitoring

## Backend Architecture
Built on Flask with a layered service architecture:
- **Web Framework**: Flask with SQLAlchemy ORM for database operations
- **Authentication**: Flask-Login for session management
- **Database Models**: User, ChatSession, ChatMessage, ActivityLog, Document, ResearchData
- **Service Layer**: Modular services including AIService, AcademicTools, and WebResearcher
- **AI Integration**: Multi-model support through a unified AIService interface
- **Academic Tools**: Specialized classes for report generation (HTML, PDF, DOCX formats)

## Data Storage Solutions
- **Primary Database**: SQLAlchemy with support for PostgreSQL (configurable via DATABASE_URL)
- **Session Storage**: Flask sessions with database persistence
- **File Storage**: Local file system for generated reports and exports
- **Export Capabilities**: Excel/CSV export functionality for admin data analysis

## Authentication and Authorization
- **User Management**: Enhanced role-based system with admin and regular user roles
- **Session Handling**: Flask-Login with secure session management and unique session IDs
- **Activity Tracking**: Comprehensive logging of user actions with IP addresses, user agents, and session tracking
- **Registration System**: Self-registration with validation and school information collection
- **Admin Features**: User promotion/demotion, account deletion, system monitoring, and health checks
- **Session Isolation**: Improved session management to prevent cross-user data leakage

## AI Model Integration
- **Multi-Model Support**: Unified interface supporting GPT-4o, GPT-4.1, o1-mini, o3-mini, Claude 3 Sonnet, Claude Sonnet 4, Grok-2, Grok-3, and Grok-4 models
- **Model Selection**: User-selectable AI models per conversation with provider information
- **Response Enhancement**: Advanced Korean language optimization with academic context awareness across multiple subject areas
- **Quality Assessment**: Built-in plagiarism and reliability scoring systems with real-time analysis
- **Subject-Specific Responses**: Specialized academic responses for writing, math, science, history, and literature
- **Academic Category Detection**: Automatic detection of academic categories for contextual responses

# External Dependencies

## AI Services
- **Puter.js**: Client-side AI integration platform for accessing multiple AI models without API keys
- **Model Providers**: Integration planned for OpenAI GPT-4o, Anthropic Claude, and xAI Grok

## Web Technologies
- **Bootstrap 5**: Frontend UI framework and component library
- **Font Awesome 6**: Icon library for user interface elements
- **Google Fonts**: Noto Sans KR for Korean language typography
- **ReportLab**: Python library for PDF generation and document formatting

## Document Processing
- **python-docx**: Microsoft Word document generation and manipulation
- **Trafilatura**: Web content extraction and text processing
- **BeautifulSoup**: HTML parsing and web scraping fallback
- **OpenPyXL**: Excel file generation for data exports

## Web Scraping and Research
- **Requests**: HTTP client for web content retrieval
- **Trafilatura**: Clean text extraction from web pages
- **Custom WebResearcher**: Academic-focused web research tools

## Database and Storage
- **Flask-SQLAlchemy**: ORM for database operations and model management
- **PostgreSQL**: Primary database (configurable)
- **Pandas**: Data manipulation for export functionality

## Development and Deployment
- **Flask Development Server**: Local development environment
- **ProxyFix**: Production deployment middleware for reverse proxy support
- **Werkzeug**: Security utilities for password hashing and session management