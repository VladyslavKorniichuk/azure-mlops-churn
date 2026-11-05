output "resource_group_name" {
  description = "Name of the provisioned Resource Group"
  value       = azurerm_resource_group.rg.name
}

output "acr_login_server" {
  description = "Login server URL for the Azure Container Registry"
  value       = azurerm_container_registry.acr.login_server
}

output "acr_name" {
  description = "Name of the Azure Container Registry"
  value       = azurerm_container_registry.acr.name
}

output "app_url" {
  description = "Public HTTPS URL of the deployed prediction Web App"
  value       = "https://${azurerm_linux_web_app.app.default_hostname}"
}