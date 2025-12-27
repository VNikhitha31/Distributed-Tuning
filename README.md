## Distributed Hyperparameter Tuning Framework

This project is an implementation of a distributed framework for performing machine learning model hyperparameter tuning using Docker and message queues.

The main goal of this project is to accelerate hyperparameter tuning using parallel execution of experiments, rather than sequential model training.



The framework supports both scikit-learn and PyTorch models and allows tuning using Grid Search and Bayesian Optimization techniques.

## Overview of Project

This step is crucial when building machine learning models, but it can become awfully time-consuming when done sequentially.



In this project, RabbitMQ is used to distribute the hyperparameter tuning jobs across various worker nodes; this helps to reduce the total execution time of the project.

Each worker trains a model independently with one set of given hyperparameters and saves the results into a PostgreSQL centralized database.

## Overview of Technologies Used
Python
- scikit-learn
- PyTorch
- RabbitMQ
- PostgreSQL
- Docker
- Docker Compose


## System Architecture
The system would be divided into the following parts:

- Scheduler
 - Reads experiment configuration files
 - Hyperparameter Combinations Creation
 - Dispatches tuning jobs to RabbitMQ


- RabbitMQ
 - Message queuing
 - Provides jobs to be executed to requesting workers

- Workers 
 - Consume jobs off RabbitMQ 
 - Train machine learning models 
 - Performance metrics analysis Store results in PostgreSQL 

- PostgreSQL 
 - Stores experiment metadata saves the tuning results and best scores.

## Project Structure

distributed-tuning/
├── scheduler.py
├── worker.py
├── cli.py
├── docker-compose.yml
├── Dockerfile.scheduler
├── Dockerfile.worker
├── requirements.txt
├── configs/
│ ├── rf_grid_search.yaml
│ ├── pytorch_bayesian.yaml
│ └── svm_bayesian.yaml
├── logs/
└── README.md


---

## Configuration Files

All experiments are defined using YAML configuration files located in the `configs/` folder.

Example configuration (`rf_grid_search.yaml`):

```yaml
model_type: sklearn_random_forest
search_method: grid

param_grid:
  n_estimators: [50, 100, 200]
  max_depth: [5, 10, 20, null]
  min_samples_split: [2, 5, 10]
  min_samples_leaf: [1, 2, 4]
  max_features: ["sqrt", "log2"]

data_config:
  dataset: iris
  test_size: 0.2
  random_state: 42
This configuration file acts as the input to the system.

## How the System Works

1. A YAML configuration file provided by the user that defines the model type, search method, and hyperparameter space.
2. This configuration file will be read by the CLI command and sent to the scheduler.
3. The scheduler performs a new entry in the experiment table of the PostgreSQL database.
4. The scheduler generates all possible hyper-parameter combinations based on the search strategy at hand, grid search, or Bayesian optimization.
5. Each hyperparameter combination is wrapped as a job and pushed into the RabbitMQ queue.
6. Multiple worker containers are listening to RabbitMQ queue and consuming the jobs parallelly.
7. Each worker trains the machine learning model using the assigned hyperparameters.
8. The model that has been trained is evaluated on the test dataset, and performance metrics are calculated.
9. The worker saves the outputs, along with parameters and score and execution time, to the PostgreSQL database.
10. At the end, when all jobs have been executed, the scheduler combines all results and determines the best hyperparameter setting.

---

## Input and Output

### Input
- YAML configuration files defining:
  - Model type
  - Hyperparameter search space
  - Search strategy
  - Dataset configuration

### Output
- Best hyperparameter configuration
- Best evaluation score
- Complete experiment results stored in PostgreSQL

---

## Supported Models

- Random Forest Classifier (scikit-learn)
- Support Vector Machine (scikit-learn)
- Gradient Boosting Classifier (scikit-learn)
- Multi-Layer Perceptron (PyTorch)

---

## Key Features

- Distributed hyperparameter tuning using multiple worker nodes
- Parallel execution of tuning jobs
- Support for grid search and Bayesian optimization
- Centralized result storage using PostgreSQL
- Containerized deployment using Docker and Docker Compose
- CLI-based experiment creation and monitoring

---

## Conclusion

This project demonstrates an efficient approach to hyperparameter tuning by leveraging distributed systems.  
By using message queues and parallel workers, the framework significantly reduces tuning time and improves scalability.  
The system is modular, extensible, and suitable for real-world machine learning workflows.

---

## Author

Nikhitha Saivistamsetty
