# Generate a random suffix to ensure global uniqueness for ACR and Web App names
resource "random_string" "suffix" {
  length  = 5
  special = false
  upper   = false
}

# Primary Resource Group
resource "azurerm_resource_group" "rg" {
  name     = "rg-${var.project_name}-${var.environment}"
  location = var.location

  tags = {
    Environment = var.environment
    Project     = var.project_name
    ManagedBy   = "Terraform"
  }
}

# Azure Container Registry (Basic SKU)
resource "azurerm_container_registry" "acr" {
  name                = "acr${replace(var.project_name, "-", "")}${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "Basic"
  admin_enabled       = false # Security best practice

  tags = azurerm_resource_group.rg.tags
}

# App Service Plan (Linux)
resource "azurerm_service_plan" "asp" {
  name                = "asp-${var.project_name}-${var.environment}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  os_type             = "Linux"
  sku_name            = var.app_service_sku

  tags = azurerm_resource_group.rg.tags
}

# Linux Web App for Containers
resource "azurerm_linux_web_app" "app" {
  name                = "app-${var.project_name}-${var.environment}-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  service_plan_id     = azurerm_service_plan.asp.id
  https_only          = true # Enforce HTTPS traffic only

  # System-Assigned Managed Identity for passwordless ACR authentication
  identity {
    type = "SystemAssigned"
  }

  site_config {
    always_on                               = true
    container_registry_use_managed_identity = true # Instructs Web App to use Managed Identity for ACR pull

    application_stack {
      docker_image_name   = var.docker_image_name
      docker_registry_url = "https://${azurerm_container_registry.acr.login_server}"
    }
  }

  app_settings = {
    # Expose internal container port to the Azure load balancer
    "WEBSITES_PORT" = "8000"
  }

  tags = azurerm_resource_group.rg.tags
}

# IAM Role Assignment: Grant Web App permission to pull images from ACR
resource "azurerm_role_assignment" "acr_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_linux_web_app.app.identity[0].principal_id
}