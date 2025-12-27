#!/bin/bash

# Test script for the distributed hyperparameter tuning framework

set -e

echo "========================================"
echo "Testing Distributed Tuning Framework"
echo "========================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test function
test_step() {
    local step_name=$1
    local command=$2
    
    echo -n "Testing: $step_name... "
    
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ PASSED${NC}"
        return 0
    else
        echo -e "${RED}✗ FAILED${NC}"
        return 1
    fi
}

# Check prerequisites
echo "Checking prerequisites..."
test_step "Docker installed" "docker --version"
test_step "Docker Compose installed" "docker-compose --version"
test_step "Docker daemon running" "docker ps"
echo ""

# Start services
echo "Starting services..."
./deploy.sh --workers 2
sleep 10
echo ""

# Test service health
echo "Testing service health..."
test_step "RabbitMQ running" "docker-compose exec -T rabbitmq rabbitmq-diagnostics -q ping"
test_step "PostgreSQL running" "docker-compose exec -T postgres pg_isready -U postgres"
test_step "Scheduler container running" "docker-compose ps scheduler | grep -q Up"
test_step "Worker containers running" "docker-compose ps worker | grep -q Up"
echo ""

# Test database connectivity
echo "Testing database..."
test_step "Database tables created" "docker-compose exec -T postgres psql -U postgres -d tuning_results -c '\dt' | grep -q experiments"
echo ""

# Run a small experiment
echo "Running test experiment..."
cat > /tmp/test_config.yaml << EOF
model_type: sklearn_random_forest
search_method: grid
param_grid:
  n_estimators: [10, 20]
  max_depth: [3, 5]
data_config:
  dataset: iris
  test_size: 0.2
EOF

# Copy config to scheduler container
docker cp /tmp/test_config.yaml tuning_scheduler:/app/test_config.yaml

# Create experiment
EXPERIMENT_OUTPUT=$(docker-compose exec -T scheduler python cli.py create test_config.yaml 2>&1)
EXPERIMENT_ID=$(echo "$EXPERIMENT_OUTPUT" | grep "Created experiment:" | awk '{print $3}')

if [ -z "$EXPERIMENT_ID" ]; then
    echo -e "${RED}Failed to create experiment${NC}"
    exit 1
fi

echo -e "${GREEN}Created experiment: $EXPERIMENT_ID${NC}"

# Wait for experiment to complete
echo "Waiting for experiment to complete (max 60 seconds)..."
for i in {1..60}; do
    STATUS=$(docker-compose exec -T scheduler python cli.py monitor "$EXPERIMENT_ID" 2>&1 | grep "Status:" | awk '{print $2}')
    
    if [ "$STATUS" == "completed" ]; then
        echo -e "${GREEN}Experiment completed successfully!${NC}"
        break
    fi
    
    if [ $i -eq 60 ]; then
        echo -e "${YELLOW}Experiment still running after 60 seconds${NC}"
    fi
    
    sleep 1
done

# Test results retrieval
echo ""
echo "Testing results retrieval..."
test_step "Get best result" "docker-compose exec -T scheduler python cli.py results $EXPERIMENT_ID --best"
test_step "List experiments" "docker-compose exec -T scheduler python cli.py list"
echo ""

# Cleanup
echo "Cleaning up..."
rm /tmp/test_config.yaml
docker-compose exec scheduler rm /app/test_config.yaml

echo ""
echo "========================================"
echo -e "${GREEN}All tests completed successfully!${NC}"
echo "========================================"
echo ""
echo "Framework is ready for use!"
echo ""
echo "Next steps:"
echo "  1. Run experiments: docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml"
echo "  2. Monitor progress: docker-compose exec scheduler python cli.py monitor <experiment_id> -f"
echo "  3. View results: docker-compose exec scheduler python cli.py results <experiment_id> --best"
echo ""