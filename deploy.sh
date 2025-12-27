#!/bin/bash

# Deployment script for Distributed Hyperparameter Tuning Framework

set -e  # Exit on error

echo "=========================================="
echo "Distributed Hyperparameter Tuning Setup"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Parse command line arguments
WORKERS=2
REBUILD=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --workers)
            WORKERS="$2"
            shift 2
            ;;
        --rebuild)
            REBUILD=true
            shift
            ;;
        --down)
            echo "Stopping all services..."
            docker-compose down
            echo "Services stopped successfully!"
            exit 0
            ;;
        --clean)
            echo "Cleaning up all containers, volumes, and images..."
            docker-compose down -v
            docker system prune -f
            echo "Cleanup completed!"
            exit 0
            ;;
        --help)
            echo "Usage: ./deploy.sh [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --workers N      Number of worker containers to deploy (default: 2)"
            echo "  --rebuild        Rebuild Docker images before starting"
            echo "  --down           Stop all services"
            echo "  --clean          Stop services and clean up all data"
            echo "  --help           Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

echo "Configuration:"
echo "  - Number of workers: $WORKERS"
echo "  - Rebuild images: $REBUILD"
echo ""

# Stop existing services
echo "Stopping existing services..."
docker-compose down

# Rebuild if requested
if [ "$REBUILD" = true ]; then
    echo "Rebuilding Docker images..."
    docker-compose build --no-cache
fi

# Start infrastructure services
echo "Starting infrastructure services (RabbitMQ, PostgreSQL)..."
docker-compose up -d rabbitmq postgres

echo "Waiting for services to be ready..."
sleep 10

# Check RabbitMQ health
echo "Checking RabbitMQ health..."
for i in {1..30}; do
    if docker-compose exec -T rabbitmq rabbitmq-diagnostics -q ping > /dev/null 2>&1; then
        echo "✓ RabbitMQ is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "✗ RabbitMQ failed to start"
        exit 1
    fi
    sleep 2
done

# Check PostgreSQL health
echo "Checking PostgreSQL health..."
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
        echo "✓ PostgreSQL is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "✗ PostgreSQL failed to start"
        exit 1
    fi
    sleep 2
done

# Start scheduler
echo "Starting scheduler service..."
docker-compose up -d scheduler

# Start workers
echo "Starting $WORKERS worker(s)..."
docker-compose up -d --scale worker=$WORKERS worker

echo ""
echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Services running:"
echo "  - RabbitMQ Management UI: http://localhost:15672 (guest/guest)"
echo "  - PostgreSQL: localhost:5432"
echo "  - Scheduler: Ready"
echo "  - Workers: $WORKERS running"
echo ""
echo "To run an experiment:"
echo "  docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml"
echo ""
echo "To monitor experiment:"
echo "  docker-compose exec scheduler python cli.py monitor <experiment_id> -f"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f worker"
echo ""
echo "To stop services:"
echo "  ./deploy.sh --down"
echo ""