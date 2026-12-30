import json, os, tempfile
p = tempfile.mktemp(suffix=".json")
json.dump([{"ami_id": "ami-760aaa0f760aaa0fe", "name": "c", "description": "d", "owner_id": "123456789012", "public": False, "virtualization_type": "hvm", "architecture": "x86_64", "state": "available", "platform": None, "image_type": "machine", "hypervisor": "xen", "root_device_name": "/dev/sda1", "root_device_type": "ebs", "sriov": "simple", "creation_date": "2021-11-10T08:13:01.000Z"}], open(p, "w"))
os.environ["MOTO_AMIS_PATH"] = p
import boto3, moto, moto.ec2.models.amis as m
print(m.__file__)
try:
    for i in range(3):
        with moto.mock_aws():
            print("reset", i, "images", len(boto3.client("ec2", region_name="us-east-1").describe_images()["Images"]))
except Exception as e: print(type(e).__name__, e)
os.remove(p)
