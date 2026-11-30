#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Campus Food Microservice — AWS EC2 Free-Tier Provisioning Script (DRY/MANUAL)
# Strict Budget: ₹0 (12-Month AWS Free Tier Eligible Resources ONLY)
#
# IMPORTANT:
# - Verify your AWS account is within the 12-month Free Tier window before running.
# - Do NOT exceed 1 running t2.micro/t3.micro instance (750 hours/month shared).
# - Do NOT exceed 30 GB total EBS storage across your account.
# ==============================================================================

AWS_REGION="${AWS_REGION:-ap-south-1}"
INSTANCE_TYPE="${INSTANCE_TYPE:-t2.micro}"   # Verify Free Tier eligibility in your region (t2.micro or t3.micro)
KEY_NAME="${KEY_NAME:-campus-food-key}"
SG_NAME="${SG_NAME:-campus-food-sg}"
INSTANCE_NAME="${INSTANCE_NAME:-campus-food-ec2}"
MY_IP_CIDR="${MY_IP_CIDR:?Set MY_IP_CIDR to your public IP/32, e.g. 203.0.113.10/32}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[1/5] Resolving latest Ubuntu 22.04 LTS AMI in ${AWS_REGION}..."
AMI_ID=$(aws ssm get-parameter \
  --region "${AWS_REGION}" \
  --name "/aws/service/canonical/ubuntu/server/22.04/stable/current/amd64/hvm/ebs-gp2/ami-id" \
  --query "Parameter.Value" \
  --output text)
echo "Using AMI: ${AMI_ID}"

echo "[2/5] Creating EC2 Key Pair (${KEY_NAME}) if missing..."
if ! aws ec2 describe-key-pairs --region "${AWS_REGION}" --key-names "${KEY_NAME}" >/dev/null 2>&1; then
  aws ec2 create-key-pair \
    --region "${AWS_REGION}" \
    --key-name "${KEY_NAME}" \
    --query "KeyMaterial" \
    --output text > "${KEY_NAME}.pem"
  chmod 400 "${KEY_NAME}.pem"
  echo "Saved private key to ${KEY_NAME}.pem (keep secure, never commit to Git)."
fi

echo "[3/5] Creating Security Group (${SG_NAME})..."
VPC_ID=$(aws ec2 describe-vpcs --region "${AWS_REGION}" --filters "Name=isDefault,Values=true" --query "Vpcs[0].VpcId" --output text)
SG_ID=$(aws ec2 describe-security-groups --region "${AWS_REGION}" --filters "Name=group-name,Values=${SG_NAME}" "Name=vpc-id,Values=${VPC_ID}" --query "SecurityGroups[0].GroupId" --output text)

if [ "${SG_ID}" = "None" ] || [ -z "${SG_ID}" ]; then
  SG_ID=$(aws ec2 create-security-group \
    --region "${AWS_REGION}" \
    --group-name "${SG_NAME}" \
    --description "Campus Food Microservice SG (SSH restricted, HTTP/HTTPS public for Caddy)" \
    --vpc-id "${VPC_ID}" \
    --query "GroupId" \
    --output text)

  aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${SG_ID}" --protocol tcp --port 22 --cidr "${MY_IP_CIDR}"
  aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${SG_ID}" --protocol tcp --port 80 --cidr 0.0.0.0/0
  aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${SG_ID}" --protocol tcp --port 443 --cidr 0.0.0.0/0
fi
echo "Using Security Group: ${SG_ID}"

echo "[4/5] Launching ${INSTANCE_TYPE} with 20 GB gp3 EBS (within 30 GB Free Tier)..."
INSTANCE_ID=$(aws ec2 run-instances \
  --region "${AWS_REGION}" \
  --image-id "${AMI_ID}" \
  --instance-type "${INSTANCE_TYPE}" \
  --key-name "${KEY_NAME}" \
  --security-group-ids "${SG_ID}" \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":20,"VolumeType":"gp3","DeleteOnTermination":true}}]' \
  --user-data "file://${SCRIPT_DIR}/ec2-user-data.sh" \
  --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=${INSTANCE_NAME}},{Key=Service,Value=food-microservice}]" \
  --query "Instances[0].InstanceId" \
  --output text)

echo "[5/5] Waiting for instance ${INSTANCE_ID} to enter running state..."
aws ec2 wait instance-running --region "${AWS_REGION}" --instance-ids "${INSTANCE_ID}"

PUBLIC_IP=$(aws ec2 describe-instances \
  --region "${AWS_REGION}" \
  --instance-ids "${INSTANCE_ID}" \
  --query "Reservations[0].Instances[0].PublicIpAddress" \
  --output text)

echo "=================================================================="
echo "EC2 Instance Ready: ${INSTANCE_ID}"
echo "Public IP:          ${PUBLIC_IP}"
echo "Next steps:"
echo "  1. Point your DuckDNS subdomain to ${PUBLIC_IP}."
echo "  2. Copy infrastructure/food-deploy/* to /opt/campus-food on EC2."
echo "  3. Set DOMAIN_NAME=<sub.duckdns.org> in .env and run:"
echo "     docker compose -f docker-compose.food.prod.yml up -d"
echo "=================================================================="
