output "instance_id" {
  description = "Demo EC2 instance; inspect EC2 console system log or cloud-init over SSH for startup failures."
  value       = aws_instance.demo.id
}

output "demo_url" {
  description = "HTTP demonstration URL, accessible only from allowed_cidr; not a production TLS deployment."
  value       = "http://${aws_instance.demo.public_ip}:8080"
}

output "ssh_command" {
  description = "SSH requires the configured existing key pair; supply its private key locally using -i."
  value       = "ssh ubuntu@${aws_instance.demo.public_ip}"
}

output "dataset_clock" {
  description = "Business/evaluation clock, independent of instance runtime session expiry."
  value       = "2026-12-01T21:30:00+05:30"
}
