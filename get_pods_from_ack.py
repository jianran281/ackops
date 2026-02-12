"""
Python script to connect to Alibaba Cloud Container Service for Kubernetes (ACK) cluster
and list all pods in all namespaces.
"""

import os
import base64
from kubernetes import client, config
from alibabacloud_cs20151215.client import Client as CSClient
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_credentials.client import Client as CredentialClient
from alibabacloud_credentials.models import Config as CredentialConfig


def get_ack_cluster_kubeconfig(cluster_id, region_id=None):
    """
    Get kubeconfig for ACK cluster using Alibaba Cloud API
    
    Args:
        cluster_id (str): The ID of the ACK cluster
        region_id (str): The region ID where the cluster is located
    
    Returns:
        dict: Kubeconfig dictionary
    """
    # Initialize credential client
    cred_config = CredentialConfig(
        type='access_key',  # You can also use 'sts', 'ecs_ram_role', etc.
        access_key_id=os.getenv('ALIBABA_CLOUD_ACCESS_KEY_ID'),
        access_key_secret=os.getenv('ALIBABA_CLOUD_ACCESS_KEY_SECRET')
    )
    credential_client = CredentialClient(cred_config)
    
    # Configure OpenAPI model
    config_obj = open_api_models.Config(
        credential=credential_client,
        endpoint=f'cs.{region_id}.aliyuncs.com' if region_id else 'cs.aliyuncs.com',
        region_id=region_id
    )
    
    # Create CS client
    cs_client = CSClient(config_obj)
    
    # Get cluster details (including kubeconfig)
    try:
        response = cs_client.describe_cluster_user_kubeconfig(cluster_id)
        kubeconfig_data = response.body
        return kubeconfig_data
    except Exception as e:
        print(f"Error getting kubeconfig: {e}")
        return None


def load_kubeconfig_from_data(kubeconfig_data):
    """
    Load kubeconfig from data dictionary
    """
    # Create temporary kubeconfig file
    import tempfile
    import yaml
    
    # Decode the certificate if it's base64 encoded
    if 'certificate_authority_data' in kubeconfig_data['clusters'][0]['cluster']:
        ca_data = kubeconfig_data['clusters'][0]['cluster']['certificate_authority_data']
        kubeconfig_data['clusters'][0]['cluster']['certificate_authority_data'] = ca_data
    
    # Write kubeconfig to temporary file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.kubeconfig') as f:
        yaml.dump(kubeconfig_data, f)
        temp_kubeconfig_path = f.name
    
    # Load the kubeconfig
    config.load_kube_config(config_file=temp_kubeconfig_path)
    
    # Clean up temporary file
    os.remove(temp_kubeconfig_path)


def connect_to_ack_and_get_pods(cluster_id, region_id=None):
    """
    Connect to ACK cluster and get all pods
    
    Args:
        cluster_id (str): The ID of the ACK cluster
        region_id (str): The region ID where the cluster is located
    
    Returns:
        list: List of pods with their details
    """
    try:
        # Get kubeconfig from ACK cluster
        kubeconfig_data = get_ack_cluster_kubeconfig(cluster_id, region_id)
        
        if not kubeconfig_data:
            raise Exception("Failed to get kubeconfig from ACK cluster")
        
        # Load kubeconfig
        load_kubeconfig_from_data(kubeconfig_data)
        
        # Create Kubernetes API client
        v1 = client.CoreV1Api()
        
        # Get all pods in all namespaces
        ret = v1.list_pod_for_all_namespaces(watch=False)
        
        pods_info = []
        for pod in ret.items:
            pod_info = {
                'name': pod.metadata.name,
                'namespace': pod.metadata.namespace,
                'status': pod.status.phase,
                'node': pod.spec.node_name,
                'creation_timestamp': pod.metadata.creation_timestamp,
                'labels': pod.metadata.labels
            }
            
            # Get container info
            containers = []
            for container in pod.spec.containers:
                container_info = {
                    'name': container.name,
                    'image': container.image
                }
                containers.append(container_info)
            pod_info['containers'] = containers
            
            pods_info.append(pod_info)
        
        return pods_info
        
    except Exception as e:
        print(f"Error connecting to ACK cluster: {e}")
        return []


def main():
    """
    Main function to demonstrate how to connect to ACK and get pods
    """
    # Get cluster information from environment variables or set directly
    cluster_id = os.getenv('ALIBABA_CLOUD_CLUSTER_ID')
    region_id = os.getenv('ALIBABA_CLOUD_REGION_ID', 'cn-hangzhou')  # Default region
    
    if not cluster_id:
        print("Please set ALIBABA_CLOUD_CLUSTER_ID environment variable")
        return
    
    print(f"Connecting to ACK cluster: {cluster_id} in region: {region_id}")
    
    # Get pods from the cluster
    pods = connect_to_ack_and_get_pods(cluster_id, region_id)
    
    if pods:
        print(f"\nFound {len(pods)} pods:")
        print("-" * 80)
        for pod in pods:
            print(f"Name: {pod['name']}")
            print(f"Namespace: {pod['namespace']}")
            print(f"Status: {pod['status']}")
            print(f"Node: {pod['node']}")
            print(f"Containers: {[c['name'] + ':' + c['image'] for c in pod['containers']]}")
            print("-" * 80)
    else:
        print("No pods found or error occurred")


if __name__ == "__main__":
    main()