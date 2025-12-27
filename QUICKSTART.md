# Quick Start Guide

Get up and running with the Distributed Hyperparameter Tuning Framework in 5 minutes!

## ⚡ Prerequisites Check

```bash
# Verify Docker
docker --version
# Expected: Docker version 20.10.x or higher

# Verify Docker Compose
docker-compose --version
# Expected: Docker Compose version 2.x.x or higher

# Verify Docker is running
docker ps
# Expected: No errors
```

## 🚀 Installation (2 minutes)

### Step 1: Create Project Directory

```bash
mkdir distributed-tuning
cd distributed-tuning
```

### Step 2: Copy All Files

Copy all the provided files into your project directory:

- `scheduler.py`
- `worker.py`
- `cli.py`
- `requirements.txt`
- `Dockerfile.scheduler`
- `Dockerfile.worker`
- `docker-compose.yml`
- `deploy.sh`
- Sample config files into `configs/` directory

Your directory structure should look like:

```
distributed-tuning/
├── scheduler.py
├── worker.py
├── cli.py
├── requirements.txt
├── Dockerfile.scheduler
├── Dockerfile.worker
├── docker-compose.yml
├── deploy.sh
├── configs/
│   ├── rf_grid_search.yaml
│   ├── pytorch_bayesian.yaml
│   ├── svm_bayesian.yaml
│   └── gbt_grid_search.yaml
└── README.md
```

### Step 3: Make Script Executable

```bash
chmod +x deploy.sh
chmod +x test_framework.sh  # If you have the test script
```

## 🎯 First Experiment (3 minutes)

### Step 1: Deploy the Framework

```bash
./deploy.sh --workers 2
```

Wait for the message: "Deployment Complete!"

### Step 2: Run Your First Experiment

```bash
docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml
```

You'll see output like:
```
✓ Created experiment: abc12345-6789-...
Dispatching jobs to workers...
✓ All jobs dispatched
```

**Copy the experiment ID** (the long string like `abc12345-6789-...`)

### Step 3: Monitor Progress

```bash
docker-compose exec scheduler python cli.py monitor <experiment_id> -f
```

Replace `<experiment_id>` with your actual experiment ID.

You'll see real-time updates:
```
Experiment: abc12345...
Status: running
Progress: 8/48
Best Score: 0.9667
Avg Score: 0.9234
```

Press `Ctrl+C` to stop monitoring (the experiment continues running).

### Step 4: Get Results

```bash
docker-compose exec scheduler python cli.py results <experiment_id> --best
```

Output:
```
Best Result for Experiment: abc12345...

Score: 0.9667
Execution Time: 2.34s

Parameters:
  n_estimators: 200
  max_depth: 10
  min_samples_split: 2

Metrics:
  accuracy: 0.9667
  precision: 0.9673
  recall: 0.9667
  f1: 0.9668
```

## 🎉 Success!

You've successfully:
- ✅ Deployed the distributed tuning framework
- ✅ Created your first experiment
- ✅ Monitored its progress
- ✅ Retrieved the best results

## 🔥 What's Next?

### Try Different Models

```bash
# Gradient Boosting
docker-compose exec scheduler python cli.py create configs/gbt_grid_search.yaml

# Support Vector Machine (Bayesian)
docker-compose exec scheduler python cli.py create configs/svm_bayesian.yaml

# PyTorch Neural Network (Bayesian)
docker-compose exec scheduler python cli.py create configs/pytorch_bayesian.yaml
```

### Scale Up Workers

```bash
# Add more workers for faster processing
docker-compose up -d --scale worker=4
```

### List All Experiments

```bash
docker-compose exec scheduler python cli.py list
```

### View Infrastructure

- **RabbitMQ Management**: http://localhost:15672 (guest/guest)
- **View Logs**: `docker-compose logs -f worker`

## 🛠️ Common Commands Reference

```bash
# Create experiment
docker-compose exec scheduler python cli.py create <config_file>

# Monitor experiment
docker-compose exec scheduler python cli.py monitor <exp_id> -f

# Get best result
docker-compose exec scheduler python cli.py results <exp_id> --best

# List experiments
docker-compose exec scheduler python cli.py list

# View logs
docker-compose logs -f worker

# Stop everything
./deploy.sh --down

# Clean everything
./deploy.sh --clean
```

## 📝 Create Custom Experiment

Create `configs/my_experiment.yaml`:

```yaml
model_type: sklearn_random_forest
search_method: grid

param_grid:
  n_estimators: [50, 100, 200]
  max_depth: [5, 10, 20]
  min_samples_split: [2, 5]

data_config:
  dataset: iris
  test_size: 0.2
```

Run it:

```bash
docker-compose exec scheduler python cli.py create configs/my_experiment.yaml
```

## 🐛 Troubleshooting

### Services won't start?

```bash
# Clean and restart
./deploy.sh --clean
./deploy.sh --rebuild --workers 2
```

### Workers not processing?

```bash
# Check worker logs
docker-compose logs worker

# Restart workers
docker-compose restart worker
```

### Can't connect to database?

```bash
# Restart PostgreSQL
docker-compose restart postgres

# Check status
docker-compose exec postgres pg_isready
```

## 📚 Learn More

- See `README.md` for comprehensive documentation
- Check `example_usage.py` for programmatic examples
- Run `test_framework.sh` to verify installation

## 💡 Pro Tips

1. **Start small**: Begin with grid search on small parameter spaces
2. **Monitor resources**: Use `docker stats` to watch CPU/memory
3. **Use Bayesian for large spaces**: More efficient than grid search
4. **Save your configs**: Keep experiment configs in version control
5. **Scale gradually**: Add workers based on actual workload

## 🎓 Example Workflow

```bash
# 1. Deploy
./deploy.sh --workers 3

# 2. Create experiment
docker-compose exec scheduler python cli.py create configs/rf_grid_search.yaml
# Output: Experiment ID: abc123...

# 3. Monitor (optional)
docker-compose exec scheduler python cli.py monitor abc123... -f

# 4. Get results
docker-compose exec scheduler python cli.py results abc123... --best

# 5. Try another model
docker-compose exec scheduler python cli.py create configs/pytorch_bayesian.yaml
```

---

**You're ready to tune! 🚀**

For detailed documentation, see `README.md`