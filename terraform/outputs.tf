output "project_name" {
  description = "Nom du projet"
  value       = var.project_name
}

output "docker_network_name" {
  description = "Nom du réseau Docker créé"
  value       = docker_network.mobilite_network.name
}
