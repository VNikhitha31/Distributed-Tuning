# Project Structure

Complete file organization and description for the Distributed Hyperparameter Tuning Framework.

## 📁 Directory Tree

```
distributed-tuning/
│
├── Core Python Files
│   ├── scheduler.py                 # Scheduler service (job dispatcher)
│   ├── worker.py                    # Worker service (job processor)
│   └── cli.py                       # Command-line interface
│
├── Docker Configuration
│   ├── Dockerfile.scheduler         # Scheduler container definition
│   ├── Dockerfile.worker           # Worker container definition
│   ├── docker-compose.yml          # Multi-container orchestration
│   └── requirements.txt            # Python dependencies
│
├── Deployment & Testing
│   ├── deploy.sh                   # Deployment automation script
│   └── test_framework.sh           # Integration test script
│
├── Configuration Files
│   └── configs/
│       ├── rf_grid_search.yaml     # Random Forest grid search
│       ├── pytorch_bayesian.yaml   # PyTorch Bayesian optimization
│       ├── svm_bayesian.yaml       # SVM Bayesian optimization
│       └── gbt_grid_search.yaml    # Gradient Boosting grid search
│
├── Documentation
│   ├── README.md                   # Comprehensive documentation
│   ├── QUICKSTART.md              # Quick start guide
│   └── PROJECT_STRUCTURE.md       # This file
│
├── Examples & Utilities
│   ├── example_usage.py           # Programmatic usage examples
│   └── .gitignore                 # Git ignore rules
│
└── Runtime Directories (created automatically)
    ├── logs/                      # Application logs
    └── best_configuration.json    # Exported results (generated)
```

## 📄 File Descriptions

### Core Application Files

#### `scheduler.py` (600+ lines)
**Purpose**: Main orchestration service that manages experiments and dispatches jobs.

**Key Components**:
- `HyperparameterSpace`: Defines and samples from parameter spaces
- `BayesianOptimizer`: Implements Bayesian optimization with Gaussian Processes
- `Scheduler`: Main class that creates experiments and dispatches jobs

**Responsibilities**:
- Connect to RabbitMQ and PostgreSQL
- Create experiment records in database
- Generate hyperparameter combinations (grid or Bayesian)
- Dispatch jobs to RabbitMQ queue
- Monitor experiment progress
- Track best configurations

**Usage**: Runs inside Docker scheduler container, called via CLI

---

#### `worker.py` (500+ lines)
**Purpose**: Worker service that executes tuning jobs in parallel.

**Key Components**:
- `PyTorchMLP`: Neural network implementation for PyTorch models
- `ModelTrainer`: Handles training and evaluation of all model types
- `Worker`: Main worker class that consumes and processes jobs

**Responsibilities**:
- Consume jobs from RabbitMQ queue
- Load and prepare datasets
- Train models with specified hyperparameters
- Evaluate model performance
- Store results in PostgreSQL
- Update experiment statistics

**Supported Models**:
- sklearn: RandomForest, GradientBoosting, SVM, LogisticRegression
- pytorch: Multi-layer Perceptron (MLP)

**Usage**: Multiple instances run as Docker worker containers

---

#### `cli.py` (400+ lines)
**Purpose**: Command-line interface for user interaction.

**Commands**:
- `create`: Create and start new experiments
- `monitor`: Monitor experiment progress
- `results`: Retrieve experiment results
- `list`: List all experiments

**Features**:
- Real-time progress monitoring
- Formatted result display with tabulate
- Support for YAML and JSON configs
- Connection configuration options

**Usage**: 
```bash
docker-compose exec scheduler python cli.py <command> [options]
```

---

### Docker Configuration

#### `docker-compose.yml`
**Purpose**: Orchestrates all services with Docker Compose.

**Services Defined**:
1. **rabbitmq**: Message broker (port 5672, management UI 15672)
2. **postgres**: Database (port 5432)
3. **scheduler**: Orchestration service
4. **worker**: Processing services (scalable)

**Features**:
- Health checks for all services
- Automatic dependency management
- Volume persistence
- Network isolation
- Scalable worker deployment

---

#### `Dockerfile.scheduler` & `Dockerfile.worker`
**Purpose**: Container definitions for scheduler and worker services.

**Base Image**: `python:3.10-slim`

**Includes**:
- System dependencies (gcc, g++)
- Python dependencies from requirements.txt
- Application source code
- Log directories

**Differences**:
- Scheduler: Keeps container running for CLI commands
- Worker: Automatically starts worker process

---

#### `requirements.txt`
**Purpose**: Python package dependencies.

**Categories**:
- **Message Queue**: pika (RabbitMQ client)
- **Database**: psycopg2-binary (PostgreSQL client)
- **ML Frameworks**: scikit-learn, torch
- **Optimization**: scipy (for Bayesian optimization)
- **Utilities**: PyYAML, tabulate, numpy

**Total Size**: ~500MB when installed

---

### Deployment Scripts

#### `deploy.sh`
**Purpose**: Automated deployment and management script.

**Features**:
- Service health checks
- Configurable worker count
- Rebuild option
- Cleanup commands
- Status reporting

**Options**:
```bash
--workers N     # Number of worker containers
--rebuild       # Rebuild Docker images
--down          # Stop all services
--clean         # Clean all data
--help          # Show usage
```

**Usage Examples**:
```bash
./deploy.sh --workers 4
./deploy.sh --rebuild --workers 2
./deploy.sh --down
```

---

#### `test_framework.sh`
**Purpose**: Comprehensive integration testing script.

**Tests**:
- Prerequisites verification
- Service health checks
- Database connectivity
- Full experiment workflow
- Result retrieval

**Output**: Color-coded pass/fail results

**Usage**:
```bash
chmod +x test_framework.sh
./test_framework.sh
```

---

### Configuration Files

#### Sample Configurations

All configs follow this structure:

```yaml
model_type: <model_name>
search_method: <grid|bayesian>
n_iterations: <int>  # Only for Bayesian
param_grid:
  param1: [val1, val2, ...]
  param2: [val1, val2, ...]
data_config:
  dataset: <dataset_name>
  test_size: <float>
  random_state: <int>
```

**Available Configs**:

1. **rf_grid_search.yaml**: Random Forest with exhaustive grid search
   - Total combinations: ~96 jobs
   - Best for: Baseline performance

2. **pytorch_bayesian.yaml**: Neural network with intelligent search
   - Iterations: 30
   - Best for: Deep learning hyperparameters

3. **svm_bayesian.yaml**: SVM with efficient exploration
   - Iterations: 25
   - Best for: Small to medium datasets

4. **gbt_grid_search.yaml**: Gradient Boosting comprehensive search
   - Total combinations: ~216 jobs
   - Best for: Production model tuning

---

### Documentation

#### `README.md` (5000+ lines)
**Comprehensive guide covering**:
- Architecture overview
- Installation instructions
- Usage guide for all features
- Configuration reference
- Troubleshooting
- Performance tuning
- Best practices
- API reference

---

#### `QUICKSTART.md` (500+ lines)
**Quick start guide with**:
- 5-minute setup
- First experiment walkthrough
- Common commands
- Troubleshooting tips

---

### Examples

#### `example_usage.py`
**Purpose**: Demonstrates programmatic usage without Docker.

**6 Complete Examples**:
1. Basic Random Forest experiment
2. Bayesian optimization
3. Hyperparameter space operations
4. Direct Bayesian optimizer usage
5. Multiple experiments comparison
6. Custom workflow with result export

**Usage**:
```bash
python example_usage.py
```

---

## 🔄 Data Flow

```
User → CLI → Scheduler → RabbitMQ → Workers → PostgreSQL
                                        ↓
                                    Results ← User
```

### Detailed Flow:

1. **User creates experiment** via CLI
2. **Scheduler**:
   - Creates experiment record
   - Generates hyperparameter combinations
   - Dispatches jobs to RabbitMQ
3. **RabbitMQ**:
   - Queues jobs
   - Distributes to available workers
4. **Workers**:
   - Consume jobs
   - Train models
   - Evaluate performance
   - Store results in PostgreSQL
5. **PostgreSQL**:
   - Stores experiments
   - Stores all results
   - Tracks best configurations
6. **User retrieves results** via CLI

---

## 📊 Database Schema

### `experiments` Table
```sql
- experiment_id (VARCHAR, PK)
- model_type (VARCHAR)
- search_method (VARCHAR)
- status (VARCHAR)
- total_jobs (INTEGER)
- completed_jobs (INTEGER)
- best_score (FLOAT)
- best_params (JSONB)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

### `results` Table
```sql
- result_id (SERIAL, PK)
- experiment_id (VARCHAR, FK)
- job_id (VARCHAR, UNIQUE)
- params (JSONB)
- score (FLOAT)
- metrics (JSONB)
- execution_time (FLOAT)
- worker_id (VARCHAR)
- created_at (TIMESTAMP)
```

**Indexes**:
- `idx_experiment_id` on `results(experiment_id)`
- `idx_score` on `results(score DESC)`

---

## 🔧 Key Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Message Queue | RabbitMQ 3.12 | Job distribution |
| Database | PostgreSQL 15 | Result storage |
| Containerization | Docker + Compose | Deployment |
| ML Framework 1 | scikit-learn 1.3 | Classical ML |
| ML Framework 2 | PyTorch 2.1 | Deep learning |
| Optimization | Gaussian Processes | Bayesian optimization |
| Language | Python 3.10 | All services |

---

## 📈 Scalability

**Horizontal Scaling**:
- Workers: Scale from 1 to 100+ instances
- RabbitMQ: Can use clustering for high availability
- PostgreSQL: Can use read replicas

**Resource Requirements**:
- Minimum: 4GB RAM, 2 CPU cores
- Recommended: 8GB RAM, 4+ CPU cores
- Per Worker: ~500MB RAM, 1 CPU core

---

## 🔐 Security Considerations

**Current Implementation**:
- Default passwords (should be changed in production)
- Local network only
- No authentication on CLI

**Production Recommendations**:
1. Change default passwords
2. Use environment variables for secrets
3. Add TLS for RabbitMQ
4. Implement user authentication
5. Use SSL for PostgreSQL
6. Add API rate limiting

---

## 🚀 Performance Characteristics

**Throughput**:
- Grid Search: Limited by total combinations
- Bayesian: Typically 20-50 iterations optimal
- Per Job: 1-60 seconds (depends on model/data)

**Latency**:
- Job dispatch: <100ms
- Result storage: <50ms
- Database queries: <10ms

**Scalability**:
- Linear scaling with workers
- Bottleneck: Database writes (can optimize)

---

## 📝 Maintenance

**Regular Tasks**:
1. Clean old experiments (>30 days)
2. Backup PostgreSQL database
3. Monitor disk usage
4. Review worker logs
5. Update dependencies

**Commands**:
```bash
# Backup database
docker-compose exec postgres pg_dump -U postgres tuning_results > backup.sql

# Clean old data
docker-compose exec postgres psql -U postgres -d tuning_results
DELETE FROM experiments WHERE created_at < NOW() - INTERVAL '30 days';

# View resource usage
docker stats
```

---

## 🎯 Extension Points

**Easy to Add**:
1. New ML models (modify `worker.py`)
2. New datasets (modify `ModelTrainer.load_data`)
3. New search strategies (extend `Scheduler`)
4. Custom metrics (modify evaluation logic)
5. Web UI (add Flask/FastAPI service)
6. Email notifications (add to scheduler)
7. Result visualization (add plotting service)

---

**For questions or issues, refer to README.md troubleshooting section.**