variable "subscription_id" {
  type        = string
  description = "The Azure Subscription ID where resources will be provisioned"
  default     = null
}

variable "project_name" {
  type        = string
  description = "Project name used as a prefix for all resources"
  default     = "mlops-churn"
}

variable "environment" {
  type        = string
  description = "Deployment environment (e.g., dev, staging, prod)"
  default     = "prod"
}

variable "location" {
  type        = string
  description = "Azure cloud region for resource deployment"
  default     = "westeurope"
}

variable "app_service_sku" {
  type        = string
  description = "Pricing tier for the App Service Plan (B1 is the most cost-effective tier)"
  default     = "B1"
}

variable "docker_image_name" {
  type        = string
  description = "Docker image name and tag to deploy from ACR"
  default     = "azure-mlops-churn:v1.0"
}