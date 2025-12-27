"""
Example Usage Script - Demonstrates programmatic usage of the framework
This script shows how to use the framework programmatically without Docker
"""

import json
import time
from scheduler import Scheduler, HyperparameterSpace, BayesianOptimizer

# ============================================================================
# Example 1: Create and Monitor an Experiment
# ============================================================================

def example_1_basic_experiment():
    """Basic example: Create a Random Forest experiment"""
    print("=" * 60)
    print("Example 1: Basic Random Forest Experiment")
    print("=" * 60)
    
    # Initialize scheduler
    scheduler = Scheduler(
        rabbitmq_host='localhost',
        postgres_host='localhost'
    )
    
    try:
        scheduler.connect()
        print("✓ Connected to services")
        
        # Define experiment configuration
        config = {
            'model_type': 'sklearn_random_forest',
            'search_method': 'grid',
            'param_grid': {
                'n_estimators': [50, 100],
                'max_depth': [5, 10],
                'min_samples_split': [2, 5]
            },
            'data_config': {
                'dataset': 'iris',
                'test_size': 0.2
            }
        }
        
        # Create experiment
        experiment_id = scheduler.create_experiment(config)
        print(f"✓ Created experiment: {experiment_id}")
        
        # Dispatch jobs
        scheduler.dispatch_jobs(experiment_id, config)
        print(f"✓ Dispatched jobs")
        
        # Monitor progress
        print("\nMonitoring progress...")
        while True:
            status = scheduler.monitor_experiment(experiment_id)
            
            if 'error' in status:
                print(f"Error: {status['error']}")
                break
            
            print(f"\rProgress: {status['progress']}, Best Score: {status['best_score']}", end='')
            
            if status['status'] == 'completed':
                print("\n✓ Experiment completed!")
                break
            
            time.sleep(2)
        
        # Get best result
        best_result = scheduler.get_best_result(experiment_id)
        print(f"\nBest Result:")
        print(f"  Score: {best_result['score']:.4f}")
        print(f"  Parameters: {best_result['params']}")
        
    finally:
        scheduler.close()


# ============================================================================
# Example 2: Bayesian Optimization
# ============================================================================

def example_2_bayesian_optimization():
    """Example using Bayesian optimization"""
    print("\n" + "=" * 60)
    print("Example 2: Bayesian Optimization")
    print("=" * 60)
    
    scheduler = Scheduler(
        rabbitmq_host='localhost',
        postgres_host='localhost'
    )
    
    try:
        scheduler.connect()
        
        # Configuration with Bayesian optimization
        config = {
            'model_type': 'sklearn_gradient_boosting',
            'search_method': 'bayesian',
            'n_iterations': 20,
            'param_grid': {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.1, 0.2],
                'max_depth': [3, 5, 7],
                'min_samples_split': [2, 5, 10]
            },
            'data_config': {
                'dataset': 'wine',
                'test_size': 0.2
            }
        }
        
        experiment_id = scheduler.create_experiment(config)
        print(f"Created experiment: {experiment_id}")
        
        scheduler.dispatch_jobs(experiment_id, config)
        print("Jobs dispatched (Bayesian optimization will intelligently sample)")
        
        # Monitor
        while True:
            status = scheduler.monitor_experiment(experiment_id)
            if status['status'] == 'completed':
                break
            time.sleep(2)
        
        print(f"\n✓ Best Score: {status['best_score']:.4f}")
        
    finally:
        scheduler.close()


# ============================================================================
# Example 3: Working with Hyperparameter Spaces
# ============================================================================

def example_3_hyperparameter_space():
    """Example of working with hyperparameter spaces"""
    print("\n" + "=" * 60)
    print("Example 3: Hyperparameter Space Operations")
    print("=" * 60)
    
    # Define parameter space
    param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [5, 10, 20],
        'learning_rate': [0.01, 0.1]
    }
    
    space = HyperparameterSpace(param_grid)
    
    # Grid search combinations
    combinations = space.grid_search_combinations()
    print(f"\nGrid Search:")
    print(f"  Total combinations: {len(combinations)}")
    print(f"  First 3 combinations:")
    for i, combo in enumerate(combinations[:3]):
        print(f"    {i+1}. {combo}")
    
    # Random sampling
    random_samples = space.random_sample(n_samples=5)
    print(f"\nRandom Samples:")
    for i, sample in enumerate(random_samples):
        print(f"  {i+1}. {sample}")


# ============================================================================
# Example 4: Bayesian Optimizer Direct Usage
# ============================================================================

def example_4_bayesian_optimizer():
    """Example of using the Bayesian optimizer directly"""
    print("\n" + "=" * 60)
    print("Example 4: Direct Bayesian Optimizer Usage")
    print("=" * 60)
    
    # Define search space
    param_grid = {
        'learning_rate': [0.001, 0.01, 0.1],
        'hidden_dim': [32, 64, 128],
        'dropout': [0.1, 0.2, 0.3, 0.4, 0.5]
    }
    
    space = HyperparameterSpace(param_grid)
    optimizer = BayesianOptimizer(space, n_initial=3)
    
    print("\nSimulating Bayesian optimization:")
    
    # Simulate some iterations
    for i in range(10):
        # Get next suggestion
        params = optimizer.suggest_next()
        
        # Simulate training and getting a score (normally you'd train a model)
        # Here we just use a dummy function
        score = 0.7 + 0.2 * (i / 10) + 0.1 * (params['learning_rate'] == 0.01)
        
        # Update optimizer
        optimizer.update(params, score)
        
        print(f"  Iteration {i+1}: Score={score:.4f}, Params={params}")
    
    # Best result
    best_idx = optimizer.y_observed.index(max(optimizer.y_observed))
    best_params = optimizer._array_to_params(optimizer.X_observed[best_idx])
    best_score = optimizer.y_observed[best_idx]
    
    print(f"\nBest Result:")
    print(f"  Score: {best_score:.4f}")
    print(f"  Parameters: {best_params}")


# ============================================================================
# Example 5: Multiple Experiments
# ============================================================================

def example_5_multiple_experiments():
    """Run and compare multiple experiments"""
    print("\n" + "=" * 60)
    print("Example 5: Multiple Experiments Comparison")
    print("=" * 60)
    
    scheduler = Scheduler(
        rabbitmq_host='localhost',
        postgres_host='localhost'
    )
    
    try:
        scheduler.connect()
        
        # Define multiple configurations
        configs = [
            {
                'name': 'Random Forest',
                'model_type': 'sklearn_random_forest',
                'search_method': 'grid',
                'param_grid': {
                    'n_estimators': [50, 100],
                    'max_depth': [5, 10]
                }
            },
            {
                'name': 'Gradient Boosting',
                'model_type': 'sklearn_gradient_boosting',
                'search_method': 'grid',
                'param_grid': {
                    'n_estimators': [50, 100],
                    'learning_rate': [0.1, 0.2]
                }
            }
        ]
        
        experiments = []
        
        # Create all experiments
        for config in configs:
            config['data_config'] = {'dataset': 'iris', 'test_size': 0.2}
            experiment_id = scheduler.create_experiment(config)
            scheduler.dispatch_jobs(experiment_id, config)
            experiments.append({
                'id': experiment_id,
                'name': config['name']
            })
            print(f"Started: {config['name']} ({experiment_id})")
        
        # Wait for all to complete
        print("\nWaiting for experiments to complete...")
        all_completed = False
        while not all_completed:
            all_completed = True
            for exp in experiments:
                status = scheduler.monitor_experiment(exp['id'])
                if status['status'] != 'completed':
                    all_completed = False
            time.sleep(2)
        
        # Compare results
        print("\nResults Comparison:")
        print("-" * 60)
        for exp in experiments:
            result = scheduler.get_best_result(exp['id'])
            print(f"{exp['name']}:")
            print(f"  Best Score: {result['score']:.4f}")
            print(f"  Best Params: {result['params']}")
            print()
        
    finally:
        scheduler.close()


# ============================================================================
# Example 6: Custom Dataset Processing
# ============================================================================

def example_6_custom_workflow():
    """Example showing a custom workflow"""
    print("\n" + "=" * 60)
    print("Example 6: Custom Workflow")
    print("=" * 60)
    
    print("\nThis example demonstrates:")
    print("  1. Creating an experiment")
    print("  2. Monitoring in real-time")
    print("  3. Analyzing results")
    print("  4. Exporting best configuration")
    
    scheduler = Scheduler(
        rabbitmq_host='localhost',
        postgres_host='localhost'
    )
    
    try:
        scheduler.connect()
        
        # Configuration
        config = {
            'model_type': 'sklearn_svm',
            'search_method': 'bayesian',
            'n_iterations': 15,
            'param_grid': {
                'C': [0.1, 1.0, 10.0],
                'kernel': ['linear', 'rbf'],
                'gamma': ['scale', 'auto']
            },
            'data_config': {
                'dataset': 'breast_cancer',
                'test_size': 0.2
            }
        }
        
        # Create and dispatch
        experiment_id = scheduler.create_experiment(config)
        scheduler.dispatch_jobs(experiment_id, config)
        
        print(f"\nExperiment ID: {experiment_id}")
        print("Monitoring progress...\n")
        
        # Real-time monitoring with detailed output
        last_completed = 0
        while True:
            status = scheduler.monitor_experiment(experiment_id)
            
            if status['status'] == 'completed':
                print("\n✓ Experiment completed!")
                break
            
            # Show updates when new results arrive
            current_completed = int(status['progress'].split('/')[0])
            if current_completed > last_completed:
                print(f"Completed: {status['progress']}")
                print(f"Current Best Score: {status['best_score']:.4f}")
                last_completed = current_completed
            
            time.sleep(1)
        
        # Analyze results
        best_result = scheduler.get_best_result(experiment_id)
        
        print("\n" + "=" * 60)
        print("Final Results")
        print("=" * 60)
        print(f"\nBest Configuration:")
        for param, value in json.loads(best_result['params']).items():
            print(f"  {param}: {value}")
        
        print(f"\nPerformance Metrics:")
        metrics = json.loads(best_result['metrics'])
        for metric, value in metrics.items():
            print(f"  {metric}: {value:.4f}")
        
        # Export configuration
        export_config = {
            'experiment_id': experiment_id,
            'model_type': config['model_type'],
            'best_score': best_result['score'],
            'best_params': json.loads(best_result['params']),
            'metrics': metrics
        }
        
        # Save to file
        with open('best_configuration.json', 'w') as f:
            json.dump(export_config, f, indent=2)
        
        print("\n✓ Best configuration saved to: best_configuration.json")
        
    finally:
        scheduler.close()


# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Run all examples"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "Distributed Hyperparameter Tuning" + " " * 15 + "║")
    print("║" + " " * 18 + "Usage Examples" + " " * 27 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    examples = {
        '1': ('Basic Random Forest Experiment', example_1_basic_experiment),
        '2': ('Bayesian Optimization', example_2_bayesian_optimization),
        '3': ('Hyperparameter Space Operations', example_3_hyperparameter_space),
        '4': ('Direct Bayesian Optimizer', example_4_bayesian_optimizer),
        '5': ('Multiple Experiments Comparison', example_5_multiple_experiments),
        '6': ('Custom Workflow', example_6_custom_workflow),
    }
    
    print("Available examples:")
    for key, (name, _) in examples.items():
        print(f"  {key}. {name}")
    print("  A. Run all examples")
    print("  Q. Quit")
    
    choice = input("\nSelect an example (1-6, A, or Q): ").strip().upper()
    
    if choice == 'Q':
        print("Goodbye!")
        return
    elif choice == 'A':
        for name, func in examples.values():
            try:
                func()
            except Exception as e:
                print(f"\nError in {name}: {str(e)}")
    elif choice in examples:
        try:
            examples[choice][1]()
        except Exception as e:
            print(f"\nError: {str(e)}")
    else:
        print("Invalid choice!")


if __name__ == '__main__':
    main()