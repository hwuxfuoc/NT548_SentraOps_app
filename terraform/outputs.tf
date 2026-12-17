output "public_ip" {
  value = aws_eip.k3s.public_ip
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/sentraops-key.pem ubuntu@${aws_eip.k3s.public_ip}"
}

output "app_dev_url" {
  value = "http://${aws_eip.k3s.public_ip}:30080/health"
}

output "app_staging_url" {
  value = "http://${aws_eip.k3s.public_ip}:30081/health"
}

output "app_prod_url" {
  value = "http://${aws_eip.k3s.public_ip}:30082/health"
}

output "argocd_url" {
  value = "http://${aws_eip.k3s.public_ip}:32080"
}
