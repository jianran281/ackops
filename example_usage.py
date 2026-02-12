"""
Example usage of the ACK connection script
"""

import os
from get_pods_from_ack import connect_to_ack_and_get_pods

# Set your credentials and cluster information
os.environ['ALIBABA_CLOUD_ACCESS_KEY_ID'] = 'your-access-key-id'
os.environ['ALIBABA_CLOUD_ACCESS_KEY_SECRET'] = 'your-access-key-secret'
os.environ['ALIBABA_CLOUD_CLUSTER_ID'] = 'your-cluster-id'

# Or you can pass the cluster ID directly to the function
cluster_id = 'your-cluster-id'
region_id = 'cn-hangzhou'  # Change to your region

# Get pods from the cluster
pods = connect_to_ack_and_get_pods(cluster_id, region_id)

# Print pod information
print(f"Found {len(pods)} pods:")
for i, pod in enumerate(pods[:5], 1):  # Print first 5 pods
    print(f"{i}. Name: {pod['name']}, Namespace: {pod['namespace']}, Status: {pod['status']}")
    
    if i == 5 and len(pods) > 5:
        print(f"... and {len(pods) - 5} more pods")
        break