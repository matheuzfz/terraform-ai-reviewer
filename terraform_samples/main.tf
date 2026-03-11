provider "aws" {
  region = "us-east-1"
}

# Falha proposital: Security group aberto para de forma global na porta 22
resource "aws_security_group" "web_sg" {
  name        = "web_security_group"
  description = "Allow SSH and HTTP"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# Melhoria proposital: Faltam tags, data sources para AMI e tipagem de instância hardcoded
resource "aws_instance" "web_server" {
  ami           = "ami-0c55b159cbfafe1f0" 
  instance_type = "t2.micro"
  
  vpc_security_group_ids = [aws_security_group.web_sg.id]
}