import boto3, requests, moto, moto.s3.responses as m
from botocore.config import Config
print(m.__file__)
print(m.ALLOWED_HEADER_OVERRIDES)
with moto.mock_aws():
    s = boto3.client("s3", region_name="us-east-1", config=Config(signature_version="s3v4"))
    s.create_bucket(Bucket="bkt")
    s.put_object(Bucket="bkt", Key="k", Body=b"0123456789", ChecksumAlgorithm="CRC32", ContentLanguage="en", CacheControl="no-cache")
    url = s.generate_presigned_url("get_object", Params={"Bucket": "bkt", "Key": "k", "ResponseContentType": "text/x", "ResponseContentLanguage": "fr", "ResponseCacheControl": "max-age=1", "ChecksumMode": "ENABLED"})
    for extra, h in [("", {}), ("", {"Range": "bytes=2-4"}), ("&response-content-range=junk&content-range=junk", {"Range": "bytes=2-4"})]:
        r = requests.get(url + extra, headers=h)
        print(h, extra, r.status_code, r.content, {k: v for k, v in r.headers.items() if k.lower() in ("content-type","content-language","cache-control","content-range","x-amz-checksum-crc32","x-amz-checksum-type")})
