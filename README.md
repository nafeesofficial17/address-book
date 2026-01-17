# Address Book API

A FastAPI-based address book application that allows users to manage addresses with geographic coordinates. The application supports CRUD operations and includes the ability to search for addresses within a specified distance from a given location.

## Features

- **Create, Read, Update, Delete (CRUD)** operations for addresses
- **Geographic coordinates** (latitude and longitude) for each address
- **Distance-based search** using the Haversine formula
- **SQLite database** for persistent storage
- **Input validation** using Pydantic models
- **Comprehensive logging** for debugging and monitoring
- **Interactive API documentation** using Swagger UI
- **RESTful API design** following best practices

## Technology Stack

- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - SQL toolkit and ORM
- **Pydantic** - Data validation using Python type annotations
- **SQLite** - Lightweight database engine
- **Uvicorn** - ASGI server implementation

## Project Structure

```
address-book/
├── main.py              # FastAPI application and API endpoints
├── models.py            # SQLAlchemy database models
├── schemas.py           # Pydantic validation schemas
├── crud.py              # Database CRUD operations
├── database.py          # Database configuration and setup
├── utils.py             # Utility functions (distance calculations)
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## Installation and Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Step-by-Step Installation

1. **Clone or download the project**
   ```bash
   cd e:\MyProjects\address-book
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   .\venv\Scripts\activate
   ```
   
   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Start the server

Use the following command to start the FastAPI application:

```bash
uvicorn main:app --reload
```

The application will start on `http://localhost:8000`

### Access the API Documentation

Once the server is running, you can access:

- **Swagger UI (Interactive API docs):** http://localhost:8000/docs
- **ReDoc (Alternative documentation):** http://localhost:8000/redoc

## API Endpoints

### 1. Create Address
- **Endpoint:** `POST /addresses/`
- **Description:** Create a new address with coordinates
- **Request Body:**
  ```json
  {
    "street": "Ajit mill, Rakhial",
    "city": "Ahmedabad",
    "state": "GJ",
    "country": "IN",
    "postal_code": "380023",
    "latitude": 23.020504,
    "longitude": 72.632942
  }
  ```

### 2. List All Addresses
- **Endpoint:** `GET /addresses/`
- **Description:** Retrieve all addresses with pagination
- **Query Parameters:**
  - `skip` (optional): Number of records to skip (default: 0)
  - `limit` (optional): Maximum records to return (default: 100)

### 3. Get Address by ID
- **Endpoint:** `GET /addresses/{address_id}`
- **Description:** Retrieve a specific address by its ID

### 4. Update Address
- **Endpoint:** `PUT /addresses/{address_id}`
- **Description:** Update an existing address (partial updates supported)
- **Request Body:** Any combination of address fields

### 5. Delete Address
- **Endpoint:** `DELETE /addresses/{address_id}`
- **Description:** Delete an address from the database

### 6. Search Nearby Addresses
- **Endpoint:** `GET /addresses/nearby/search`
- **Description:** Find addresses within a specified distance
- **Query Parameters:**
  - `latitude`: Reference latitude coordinate
  - `longitude`: Reference longitude coordinate
  - `distance_km`: Maximum distance in kilometers
- **Example:** `/addresses/nearby/search?latitude=40.7128&longitude=-74.0060&distance_km=50`

## Usage Examples

### Using cURL

**Create an address:**
```bash
curl -X POST "http://localhost:8000/addresses/" -H "Content-Type: application/json" -d "{\"street\":\"123 Main St\",\"city\":\"New York\",\"state\":\"NY\",\"country\":\"USA\",\"postal_code\":\"10001\",\"latitude\":40.7128,\"longitude\":-74.0060}"
```

**Get all addresses:**
```bash
curl -X GET "http://localhost:8000/addresses/"
```

**Search nearby addresses:**
```bash
curl -X GET "http://localhost:8000/addresses/nearby/search?latitude=40.7128&longitude=-74.0060&distance_km=50"
```

### Using the Interactive Documentation

1. Navigate to http://localhost:8000/docs
2. Click on any endpoint to expand it
3. Click "Try it out" button
4. Fill in the required parameters
5. Click "Execute" to test the endpoint
6. View the response below

## Validation Rules

- **Street, City, State, Country:** Required, non-empty strings
- **Postal Code:** Required, non-empty string (max 20 characters)
- **Latitude:** Must be between -90 and 90 degrees
- **Longitude:** Must be between -180 and 180 degrees
- All string fields are trimmed of whitespace

## Distance Calculation

The application uses the **Haversine formula** to calculate the great-circle distance between two points on Earth. This provides accurate distance calculations in kilometers, accounting for the Earth's curvature.

## Database

The application uses SQLite as its database, which creates a file named `addresses.db` in the project directory. This file is automatically created when the application starts for the first time.

## Logging

The application includes comprehensive logging for:
- Database operations
- API requests
- Error tracking
- Distance calculations

Logs are output to the console with timestamps and log levels.

## Development

### Running in Development Mode

The `--reload` flag enables auto-reload when code changes are detected:

```bash
uvicorn main:app --reload
```

### Database Reset

To reset the database, simply delete the `addresses.db` file and restart the application.

## Error Handling

The API returns appropriate HTTP status codes:
- `200` - Successful GET/PUT operations
- `201` - Successful POST (creation)
- `204` - Successful DELETE
- `404` - Resource not found
- `422` - Validation error
- `500` - Internal server error

## Testing the Application

You can test the application using:
1. The interactive Swagger UI at `/docs`
2. cURL commands
3. Postman or similar API testing tools
4. Python requests library

## Notes

- The database file (`addresses.db`) will be created automatically on first run
- All coordinates are validated to ensure they fall within valid ranges
- Distance calculations return results sorted by distance (closest first)
- The API supports partial updates - you don't need to provide all fields when updating

## Future Enhancements

Possible improvements for future versions:
- Authentication and authorization
- Batch operations for multiple addresses
- Export/import functionality (CSV, JSON)
- Advanced search filters
- Caching for improved performance
- Docker containerization

