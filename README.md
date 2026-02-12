# ACK Cluster Connection Script

This project contains Python scripts to connect to an Alibaba Cloud Container Service for Kubernetes (ACK) cluster and retrieve pod information.

## Files

- `get_pods_from_ack.py`: Main script to connect to ACK cluster and list all pods
- `example_usage.py`: Example of how to use the main script

## Requirements

- Python 3.6+
- Kubernetes Python client library
- Alibaba Cloud SDK

Install the required packages using pip:

```bash
pip install kubernetes alibabacloud_cs20151215
```

## Usage

1. Set your Alibaba Cloud credentials as environment variables:

```bash
export ALIBABA_CLOUD_ACCESS_KEY_ID=your-access-key-id
export ALIBABA_CLOUD_ACCESS_KEY_SECRET=your-access-key-secret
export ALIBABA_CLOUD_CLUSTER_ID=your-cluster-id
export ALIBABA_CLOUD_REGION_ID=your-region-id  # Optional, defaults to cn-hangzhou
```

2. Run the script:

```bash
python get_pods_from_ack.py
```

Or use the example script to customize your usage:

```bash
python example_usage.py
```

## Configuration

The script supports various authentication methods through Alibaba Cloud credentials. You can configure:

- Access Key authentication (as shown in the example)
- STS tokens
- RAM roles
- Other credential types supported by Alibaba Cloud

For production use, it's recommended to use RAM roles or STS tokens instead of Access Keys.