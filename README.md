# Distributed Hyperparameter Tuning Framework

A production-ready, scalable framework for distributed hyperparameter tuning that supports both scikit-learn and PyTorch models. This system enables parallel experimentation across a cluster of worker nodes, supporting both grid search and Bayesian optimization methods.

## 🎯 Features

- **Distributed Architecture**: Horizontally scalable worker nodes process tuning jobs in parallel
- **Multiple Search Strategies**: Grid search for exhaustive exploration, Bayesian optimization for efficient search
- **ML Framework Support**: Compatible with scikit-learn and PyTorch models
- **Persistent Results**: All experiments and results stored in PostgreSQL database
- **Easy CLI Interface**: Simple command-line tool for launching and monitoring experiments
- **Docker-Based Deployment**: Fully containerized with Docker Compose for easy deployment
- **Real-time Monitoring**: Track experiment progress and view results as they complete
- **Production Ready**: Comprehensive error handling, logging, and health checks

## 📋 Table of Contents

- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage Guide](#usage-guide)
- [Supported Models](#supported-models)
- [API Reference](#api-reference)
- [Advanced Usage](#advanced-usage)
- [Troubleshooting](#troubleshooting)
- [Performance Tuning](#performance-tuning)

## 🏗️ Architecture

The framework consists of four main components:

```
┌─────────────────┐
│   CLI Tool      │  ← User interface
└────────┬────────┘
         │
┌────────▼────────┐
│   Scheduler     │  ← Creates experiments, dispatches jobs
└────────┬────────┘
         │
    ┌────▼─────┐
    │ RabbitMQ │  ← Message queue for job distribution
    └────┬─────┘
         │
    ┌────▼─────┐
    │ Workers  │  ← Process tuning jobs in parallel (scalable)
    └────┬─────┘
         │
    ┌────▼─────┐
    │PostgreSQL│  ← Stores experiments and results
    └──────────┘
```

### Component Descriptions

1. **Scheduler Service**: 
   - Creates and manages experiments
   - Generates hyperparameter combinations
   - Dispatches jobs to the RabbitMQ queue
   - Implements Bayesian optimization logic

2. **Worker Service**: 
   - Consumes jobs from RabbitMQ
   - Trains models with specified hyperparameters
   - Evaluates model performance
   - Stores results in PostgreSQL

3. **RabbitMQ**: 
   - Message broker for job distribution
   - Ensures reliable job delivery
   - Enables horizontal scaling of workers

4. **PostgreSQL**: 
   - Stores experiment metadata
   - Persists all tuning results
   - Tracks best configurations

## 🔧 Prerequisites

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Operating System**: Linux, macOS, or Windows with WSL2
- **Resources**: Minimum 4GB RAM, 10GB free disk space

### Verify Prerequisites

```bash
# Check Docker installation
docker --version

# Check Docker Compose installation
docker-compose --version

# Verify Docker is running
docker ps
```

## 📦 Installation

### 1. Clone or Create Project Directory

```bash
mkdir distributed-tuning
cd distributed-tuning
```

### 2. Create Project Structure

```bash
# Create directory structure
mkdir -p configs logs

# Your project structure should look like this:
# distributed-tuning/
# ├── scheduler.py
# ├── worker.py
# ├── cli.py
# ├── requirements.txt
# ├── Dockerfile.scheduler
# ├── Dockerfile.worker
# ├── docker-compose.yml
# ├── deploy.sh
# ├── configs/
# │   ├── rf_grid_search.yaml
# │   ├── pytorch_bayesian.yaml
# │   ├── svm_bayesian.yaml
# │   └── gbt_grid_search.yaml
# ├── logs/
# └── README.md
```

### 3. Make Deployment Script Executable

```bash
chmod +x deploy.sh
```

### 4. Deploy the Framework

```bash
# Deploy with default 2 workers
./deploy.sh

# Deploy with custom number of workers
./deploy.sh --workers 4

# Rebuild images and deploy
./deploy.sh --rebuild --workers 3
```

The deployment script will:
- Start RabbitMQ and PostgreSQL
- Wait for services to be healthy
- Start the scheduler service
- Launch the specified number of worker containers

## 🚀 Quick Start

### 1. Start the Framework

```bash
./deploy.sh --workers 2
```

### 2. Create and Run an Experiment

```bash
# Run a Random Forest grid search experiment
docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml

# The output will show:
# ✓ Created experiment: abc123...
# Dispatching jobs to workers...
# ✓ All jobs dispatched
```

### 3. Monitor Progress

```bash
# Monitor experiment progress in real-time
docker-compose exec scheduler python cli.py monitor <experiment_id> -f

# Or check status once
docker-compose exec scheduler python cli.py monitor <experiment_id>
```

### 4. View Results

```bash
# Get best result
docker-compose exec scheduler python cli.py results <experiment_id> --best

# Get top 10 results
docker-compose exec scheduler python cli.py results <experiment_id> --limit 10
```

### 5. List All Experiments

```bash
docker-compose exec scheduler python cli.py list
```

## ⚙️ Configuration

### Experiment Configuration Files

Configuration files define the experiment parameters in YAML format. All sample configs are in the `configs/` directory.

#### Basic Configuration Structure

```yaml
# Model type to tune
model_type: sklearn_random_forest

# Search strategy: "grid" or "bayesian"
search_method: grid

# Hyperparameter search space
param_grid:
  n_estimators: [50, 100, 200]
  max_depth: [5, 10, 20, null]
  min_samples_split: [2, 5, 10]

# Dataset configuration
data_config:
  dataset: iris
  test_size: 0.2
  random_state: 42
```

#### Grid Search Configuration

Grid search exhaustively tries all parameter combinations:

```yaml
model_type: sklearn_random_forest
search_method: grid

param_grid:
  n_estimators: [50, 100]      # 2 values
  max_depth: [10, 20]           # 2 values
  min_samples_split: [2, 5]    # 2 values
  # Total combinations: 2 × 2 × 2 = 8 jobs

data_config:
  dataset: iris
  test_size: 0.2
```

#### Bayesian Optimization Configuration

Bayesian optimization intelligently explores the parameter space:

```yaml
model_type: pytorch_mlp
search_method: bayesian

# Number of iterations (intelligent sampling)
n_iterations: 30

param_grid:
  hidden_dim: [32, 64, 128, 256]
  n_layers: [1, 2, 3]
  dropout: [0.1, 0.2, 0.3, 0.4, 0.5]
  learning_rate: [0.0001, 0.001, 0.01]
  batch_size: [16, 32, 64]
  n_epochs: [30, 50, 100]
  optimizer: ["adam", "sgd"]

data_config:
  dataset: wine
  test_size: 0.2
```

### Available Datasets

- `iris`: Iris flower classification (150 samples, 4 features, 3 classes)
- `wine`: Wine classification (178 samples, 13 features, 3 classes)
- `breast_cancer`: Breast cancer classification (569 samples, 30 features, 2 classes)

## 📖 Usage Guide

### Creating Experiments

#### 1. Using Provided Configurations

```bash
# Random Forest with grid search
docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml

# PyTorch MLP with Bayesian optimization
docker-compose exec scheduler python cli.py create configs/pytorch_bayesian.yaml

# SVM with Bayesian optimization
docker-compose exec scheduler python cli.py create configs/svm_bayesian.yaml

# Gradient Boosting with grid search
docker-compose exec scheduler python cli.py create configs/gbt_grid_search.yaml
```

#### 2. Creating Custom Configurations

Create a new YAML file in the `configs/` directory:

```bash
nano configs/my_experiment.yaml
```

Add your configuration:

```yaml
model_type: sklearn_logistic
search_method: bayesian
n_iterations: 20

param_grid:
  C: [0.001, 0.01, 0.1, 1.0, 10.0]
  penalty: ["l1", "l2"]
  solver: ["liblinear", "saga"]
  max_iter: [100, 500, 1000]

data_config:
  dataset: breast_cancer
  test_size: 0.25
  random_state: 123
```

Run your experiment:

```bash
docker-compose exec scheduler python cli.py create configs/my_experiment.yaml
```

### Monitoring Experiments

#### Real-time Monitoring

```bash
# Follow experiment progress (updates every 5 seconds)
docker-compose exec scheduler python cli.py monitor <experiment_id> -f

# Custom update interval (in seconds)
docker-compose exec scheduler python cli.py monitor <experiment_id> -f -i 10
```

Output example:
```
Experiment: abc12345-6789-...
Status: running
Progress: 15/48
Best Score: 0.9667
Avg Score: 0.9234

Best Parameters:
  n_estimators: 200
  max_depth: 10
  min_samples_split: 2
```

#### One-time Status Check

```bash
docker-compose exec scheduler python cli.py monitor <experiment_id>
```

### Retrieving Results

#### Get Best Result

```bash
docker-compose exec scheduler python cli.py results <experiment_id> --best
```

Output:
```
Best Result for Experiment: abc12345...

Score: 0.9667
Execution Time: 2.34s
Worker: worker-1

Parameters:
  n_estimators: 200
  max_depth: 10
  min_samples_split: 2
  min_samples_leaf: 1

Metrics:
  accuracy: 0.9667
  precision: 0.9673
  recall: 0.9667
  f1: 0.9668
  cv_mean: 0.9533
  cv_std: 0.0242
```

#### Get Multiple Results

```bash
# Top 10 results
docker-compose exec scheduler python cli.py results <experiment_id> --limit 10

# Top 20 results
docker-compose exec scheduler python cli.py results <experiment_id> --limit 20
```

### Listing Experiments

```bash
# List recent experiments
docker-compose exec scheduler python cli.py list

# List more experiments
docker-compose exec scheduler python cli.py list --limit 50
```

## 🤖 Supported Models

### Scikit-learn Models

#### 1. Random Forest Classifier (`sklearn_random_forest`)

```yaml
model_type: sklearn_random_forest
param_grid:
  n_estimators: [50, 100, 200]
  max_depth: [5, 10, 20, null]
  min_samples_split: [2, 5, 10]
  min_samples_leaf: [1, 2, 4]
  max_features: ["sqrt", "log2"]
  criterion: ["gini", "entropy"]
```

#### 2. Gradient Boosting Classifier (`sklearn_gradient_boosting`)

```yaml
model_type: sklearn_gradient_boosting
param_grid:
  n_estimators: [50, 100, 200]
  learning_rate: [0.01, 0.1, 0.2]
  max_depth: [3, 5, 7]
  min_samples_split: [2, 5]
  min_samples_leaf: [1, 2]
  subsample: [0.8, 1.0]
```

#### 3. Support Vector Machine (`sklearn_svm`)

```yaml
model_type: sklearn_svm
param_grid:
  C: [0.1, 1.0, 10.0, 100.0]
  kernel: ["linear", "rbf", "poly"]
  gamma: ["scale", "auto"]
  degree: [2, 3, 4]
```

#### 4. Logistic Regression (`sklearn_logistic`)

```yaml
model_type: sklearn_logistic
param_grid:
  C: [0.001, 0.01, 0.1, 1.0, 10.0]
  penalty: ["l1", "l2"]
  solver: ["liblinear", "saga", "lbfgs"]
  max_iter: [100, 500, 1000]
```

### PyTorch Models

#### PyTorch MLP Classifier (`pytorch_mlp`)

```yaml
model_type: pytorch_mlp
param_grid:
  hidden_dim: [32, 64, 128, 256]
  n_layers: [1, 2, 3, 4]
  dropout: [0.0, 0.1, 0.2, 0.3, 0.5]
  learning_rate: [0.0001, 0.001, 0.01]
  batch_size: [16, 32, 64, 128]
  n_epochs: [30, 50, 100]
  optimizer: ["adam", "sgd"]
```

## 🔍 API Reference

### CLI Commands

#### `create`
Create and start a new experiment.

```bash
docker-compose exec scheduler python cli.py create <config_file> [OPTIONS]

Options:
  --monitor          Monitor progress after creation
```

#### `monitor`
Monitor experiment progress.

```bash
docker-compose exec scheduler python cli.py monitor <experiment_id> [OPTIONS]

Options:
  -f, --follow       Follow progress continuously
  -i, --interval N   Update interval in seconds (default: 5)
```

#### `results`
Retrieve experiment results.

```bash
docker-compose exec scheduler python cli.py results <experiment_id> [OPTIONS]

Options:
  --best            Show only best result
  --limit N         Number of results to show (default: 10)
```

#### `list`
List all experiments.

```bash
docker-compose exec scheduler python cli.py list [OPTIONS]

Options:
  --limit N         Number of experiments to show (default: 20)
```

### Connection Options

All CLI commands support these connection options:

```bash
--rabbitmq-host HOST        RabbitMQ host (default: localhost)
--postgres-host HOST        PostgreSQL host (default: localhost)
--postgres-db DB            PostgreSQL database (default: tuning_results)
--postgres-user USER        PostgreSQL user (default: postgres)
--postgres-password PASS    PostgreSQL password (default: postgres)
```

## 🚀 Advanced Usage

### Scaling Workers

#### Scale Up

```bash
# Add more workers during runtime
docker-compose up -d --scale worker=5
```

#### Scale Down

```bash
# Reduce number of workers
docker-compose up -d --scale worker=1
```

### Monitoring Infrastructure

#### View Service Logs

```bash
# View all logs
docker-compose logs -f

# View worker logs
docker-compose logs -f worker

# View scheduler logs
docker-compose logs -f scheduler

# View RabbitMQ logs
docker-compose logs -f rabbitmq
```

#### Access RabbitMQ Management UI

Open browser: http://localhost:15672
- Username: `guest`
- Password: `guest`

Features:
- View queues and message rates
- Monitor connection status
- Check worker consumption rates

#### Access PostgreSQL

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U postgres -d tuning_results

# Query experiments
SELECT experiment_id, model_type, status, best_score 
FROM experiments 
ORDER BY created_at DESC;

# Query results
SELECT experiment_id, score, params 
FROM results 
WHERE experiment_id = '<experiment_id>' 
ORDER BY score DESC 
LIMIT 10;
```

### Custom Deployment

#### Deploy Without Docker

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Start RabbitMQ**:
```bash
docker run -d -p 5672:5672 -p 15672:15672 rabbitmq:3.12-management
```

3. **Start PostgreSQL**:
```bash
docker run -d -p 5432:5432 -e POSTGRES_DB=tuning_results -e POSTGRES_PASSWORD=postgres postgres:15
```

4. **Start workers**:
```bash
# Terminal 1
python worker.py

# Terminal 2
python worker.py

# Terminal 3 (more workers)
python worker.py
```

5. **Run experiments**:
```bash
python cli.py create configs/rf_grid_search.yaml
```

### Batch Experiments

Create a script to run multiple experiments:

```bash
#!/bin/bash

# Run multiple experiments
experiments=(
    "configs/rf_grid_search.yaml"
    "configs/pytorch_bayesian.yaml"
    "configs/svm_bayesian.yaml"
    "configs/gbt_grid_search.yaml"
)

for config in "${experiments[@]}"; do
    echo "Starting experiment: $config"
    docker-compose exec -T scheduler python cli.py create "$config"
    sleep 5
done

echo "All experiments started!"
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Services Not Starting

**Problem**: Docker containers fail to start

**Solution**:
```bash
# Check Docker daemon
systemctl status docker

# Restart Docker
sudo systemctl restart docker

# Clean up and redeploy
./deploy.sh --clean
./deploy.sh --rebuild
```

#### 2. RabbitMQ Connection Errors

**Problem**: Workers can't connect to RabbitMQ

**Solution**:
```bash
# Check RabbitMQ status
docker-compose exec rabbitmq rabbitmq-diagnostics status

# Restart RabbitMQ
docker-compose restart rabbitmq

# Check logs
docker-compose logs rabbitmq
```

#### 3. PostgreSQL Connection Errors

**Problem**: Can't connect to database

**Solution**:
```bash
# Check PostgreSQL status
docker-compose exec postgres pg_isready

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

#### 4. Workers Not Processing Jobs

**Problem**: Jobs queued but not being processed

**Solution**:
```bash
# Check worker status
docker-compose ps worker

# Check worker logs
docker-compose logs worker

# Restart workers
docker-compose restart worker

# Scale workers
docker-compose up -d --scale worker=3
```

#### 5. Out of Memory Errors

**Problem**: Workers crashing with OOM errors

**Solution**:
```bash
# Reduce batch size in PyTorch configs
# Edit config file and lower batch_size parameter

# Reduce number of parallel workers
docker-compose up -d --scale worker=1

# Increase Docker memory limit (Docker Desktop)
# Settings → Resources → Memory → Increase
```

### Viewing Detailed Logs

```bash
# All services
docker-compose logs -f

# Specific service with timestamps
docker-compose logs -f --timestamps worker

# Last 100 lines
docker-compose logs --tail=100 worker
```

### Debugging Worker Issues

```bash
# Enter worker container
docker-compose exec worker bash

# Run worker manually
python worker.py
```

## ⚡ Performance Tuning

### Optimizing Worker Count

**Rule of thumb**: Number of workers ≤ Number of CPU cores

```bash
# For 4-core machine
./deploy.sh --workers 4

# For 8-core machine
./deploy.sh --workers 8
```

### Optimizing Batch Size

For PyTorch models:
- **Small datasets** (<1000 samples): batch_size = 16-32
- **Medium datasets** (1000-10000): batch_size = 32-64
- **Large datasets** (>10000): batch_size = 64-128

### Optimizing Search Strategy

**Use Grid Search when**:
- Parameter space is small (<100 combinations)
- You want exhaustive search
- Parameters are discrete

**Use Bayesian Optimization when**:
- Parameter space is large (>100 combinations)
- Training is expensive
- You want faster convergence

### Memory Optimization

```yaml
# For memory-constrained environments
# Reduce these parameters:

param_grid:
  batch_size: [16, 32]  # Smaller batches
  hidden_dim: [32, 64]  # Smaller networks
  n_epochs: [30, 50]    # Fewer epochs
```

### Database Optimization

```sql
-- Add indexes for faster queries (already included)
CREATE INDEX idx_experiment_id ON results(experiment_id);
CREATE INDEX idx_score ON results(score DESC);

-- Clean old experiments
DELETE FROM experiments WHERE created_at < NOW() - INTERVAL '30 days';
```

## 📊 Example Workflows

### Workflow 1: Quick Random Forest Tuning

```bash
# 1. Deploy framework
./deploy.sh --workers 2

# 2. Run grid search
docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml

# 3. Monitor progress
docker-compose exec scheduler python cli.py monitor <exp_id> -f

# 4. Get best result
docker-compose exec scheduler python cli.py results <exp_id> --best
```

### Workflow 2: Deep Learning Hyperparameter Optimization

```bash
# 1. Deploy with more workers
./deploy.sh --workers 4

# 2. Run Bayesian optimization
docker-compose exec scheduler python cli.py create configs/pytorch_bayesian.yaml

# 3. Monitor and wait for completion
docker-compose exec scheduler python cli.py monitor <exp_id> -f

# 4. Analyze top results
docker-compose exec scheduler python cli.py results <exp_id> --limit 20
```

### Workflow 3: Comparing Multiple Models

```bash
# Run experiments for different models
docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml
docker-compose exec scheduler python cli.py create configs/gbt_grid_search.yaml
docker-compose exec scheduler python cli.py create configs/svm_bayesian.yaml

# List all experiments
docker-compose exec scheduler python cli.py list

# Compare best results
docker-compose exec scheduler python cli.py results <exp_id_1> --best
docker-compose exec scheduler python cli.py results <exp_id_2> --best
docker-compose exec scheduler python cli.py results <exp_id_3> --best
```

## 🧹 Maintenance

### Regular Cleanup

```bash
# Stop all services
./deploy.sh --down

# Clean everything (removes all data!)
./deploy.sh --clean
```

### Backup Database

```bash
# Backup PostgreSQL database
docker-compose exec postgres pg_dump -U postgres tuning_results > backup.sql

# Restore database
docker-compose exec -T postgres psql -U postgres tuning_results < backup.sql
```

### Update Images

```bash
# Rebuild with latest code changes
./deploy.sh --rebuild --workers 2
```

## 📝 Best Practices

1. **Start Small**: Begin with grid search on small parameter spaces
2. **Monitor Resources**: Watch CPU/memory usage with `docker stats`
3. **Use Bayesian Optimization**: For large search spaces (>100 combinations)
4. **Scale Gradually**: Add workers based on actual workload
5. **Save Configurations**: Keep all experiment configs in version control
6. **Document Results**: Export and save best configurations
7. **Regular Backups**: Backup database regularly if results are important
8. **Clean Old Data**: Periodically remove old experiments to save space

## 🤝 Contributing

This is a complete, production-ready implementation. To extend:

1. **Add new models**: Modify `worker.py` `ModelTrainer` class
2. **Add new search strategies**: Extend `scheduler.py` `Scheduler` class
3. **Add new datasets**: Update `ModelTrainer.load_data()` method
4. **Custom metrics**: Modify evaluation logic in `worker.py`

## 📄 License

This implementation is provided as-is for educational and commercial use.

## 🙏 Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs: `docker-compose logs -f`
3. Verify services: `docker-compose ps`

## 🎓 Learning Resources

- **RabbitMQ Tutorial**: https://www.rabbitmq.com/tutorials/tutorial-one-python.html
- **PostgreSQL Guide**: https://www.postgresql.org/docs/
- **Scikit-learn Docs**: https://scikit-learn.org/stable/
- **PyTorch Tutorials**: https://pytorch.org/tutorials/
- **Docker Compose**: https://docs.docker.com/compose/

---

**Happy Hyperparameter Tuning! 🚀**