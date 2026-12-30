import boto3, moto, moto.ec2.models.amis as m
from moto.ec2.models import ec2_backends
from moto.utilities.utils import load_resource
print(m.__file__)
p = "ec2/resources/latest_amis/us-east-1.json"
print("cached object:", load_resource(p) is load_resource(p))
import os; os.environ["MOTO_EC2_LOAD_DEFAULT_AMIS"] = "true"
try:
    for i in range(3):
        with moto.mock_aws():
            c = boto3.client("ec2", region_name="us-east-1")
            print("reset", i, "images", len(c.describe_images()["Images"]))
except Exception as e: print(type(e).__name__, e)
