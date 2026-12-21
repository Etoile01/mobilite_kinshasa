variable "project_name" {
  description = "Nom du projet de mobilité à Kinshasa"
  type        = string
  default     = "mobilite_kinshasa"
}

variable "docker_network_name" {
  description = "Nom du réseau Docker du projet"
  type        = string
  default     = "mobilite_kinshasa_network"
}
