# ATM Fleet Monitoring System

A simulation-based IoT monitoring system for monitoring a
fleet of automated teller machines (ATMs).

## Project Structure

- frontend/ - Next.js monitoring dashboard
- backend/ - Python simulator and AWS Lambda functions

## Technology Stack

- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python
- Messaging: AWS IoT Core (MQTT)
- Database: Amazon DynamoDB
- Storage: Amazon S3
- Notifications: Amazon SNS

## Project Status

Under development.

All ATM data is synthetic and used strictly for simulation.

## Frontend REST API Configuration

Set `ATM_API_BASE_URL` for server-side Next.js requests to the deployed API
Gateway base URL, including the stage:

```env
ATM_API_BASE_URL=https://example.execute-api.us-east-1.amazonaws.com/Prod
```
