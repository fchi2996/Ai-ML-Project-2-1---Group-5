# Project 2.1 - AI and Machine Learning
## Group 5 
This project investigates whether machine learning can predict the performance of reinforcement learning models trained using Unity ML-Agents.

The project automates training experiments, varies selected hyperparameters, collects training statistics and combines the resulting data into a dataset for predictive modelling.

### Research Question

> Using step count, training parameters and simulation complexity, can we build a model to accurately predict model cumulative reward?

### System Architecture

The project consists of four main stages:

1. **Experiment Automation:** A Java Training Manager coordinates the execution of multiple training experiments.
    
2. **Hyperparameter Randomization:** A Python component generates different YAML configurations for each experiment.
    
3. **Training and Data Collection:** Unity ML-Agents performs the training, while a CSV Writer collects training statistics.
    
4. **Data Processing:** A Python program combines training metrics with the corresponding randomized hyperparameters to create a consolidated dataset.

### Repository structure

```
Ai-ML-Project-2-1--Group-5/
│
├── README.md
├── Dockerfile
│
├── ml-agents/
│   ├── config/
│   │   └── ppo/
│   │
│   ├── Project/
│   │   └── Automation/
│   │       ├── src/
│   │       │   ├── MLAgentLauncher.java
│   │       │   └── results/
│   │       │       └── csv_output/
│   │       │
│   │       └── randomizer/
│   │           ├── Hyperparameter.py
│   │           ├── HyperparameterRandomizer.py
│   │           ├── HyperparameterWeighted.py
│   │           └── history.json
│   │
│   ├── csv-plugin/
│   │
│   └── results/
│       └── merged/
│
└── documentation/
    ├── Automation_Instructions.md
    └── Docker_Instructions.md
```

### Running experiments (further documentation)
Installation, configuration and execution of the Java launcher, hyperparameter randomizer and CSV Writer:
- [Automation_Instructions](documentation/Automation_Instructions.md)

Docker image setup, building and running the training environment:
- [Docker_Instructions](documentation/Docker_Instructions.md)


### Experiment Outputs

The project generates several types of output:

- **Training results:** ML-Agents training data and model outputs.
    
- **CSV files:** Collected training statistics.
    
- **Randomized YAML files:** The hyperparameter configuration used for each experiment.
    
- **Training log:** Experiment IDs, execution durations and exit codes.
    
- **Consolidated dataset:** Training metrics combined with the corresponding hyperparameters.


    

    
