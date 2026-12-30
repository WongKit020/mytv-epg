"""Upload a file to Tencent COS using COS V5 signature (stdlib only).

Usage: python upload_cos.py <local_file> [object_key] [content_type]
Default object key is guide.xml.gz. Uploaded objects are marked public-read.
"""
import hashlib
import hmac
import os
import sys
import time
import urllib.request

BUCKET = "mytv-epg-1369229855"
REGION = "ap-guangzhou"
OBJECT = "guide.xml.gz"
HOST = "%s.cos.%s.myqcloud.com" % (BUCKET, REGION)


def sign(secret_id, secret_key, key_time, obj=OBJECT, headers=None):
    sign_key = hmac.new(secret_key.encode(), key_time.encode(), hashlib.sha1).hexdigest()
    headers = headers or {"host": HOST}
    keys = sorted(headers)
    header_str = "&".join("%s=%s" % (k, headers[k]) for k in keys)
    http_string = "put\n/%s\n\n%s\n" % (obj, header_str)
    http_sha1 = hashlib.sha1(http_string.encode()).hexdigest()
    string_to_sign = "sha1\n%s\n%s\n" % (key_time, http_sha1)
    signature = hmac.new(sign_key, string_to_sign.encode(), hashlib.sha1).hexdigest()
    return (
        "q-sign-algorithm=sha1&q-ak=%s&q-sign-time=%s&q-key-time=%s"
        "&q-header-list=%s&q-url-param-list=&q-signature=%s"
        % (secret_id, key_time, key_time, ";".join(keys), signature)
    )


def main():
    secret_id = os.environ["TENCENT_SECRETID"]
    secret_key = os.environ["TENCENT_SECRETKEY"]
    now = int(time.time())
    key_time = "%d;%d" % (now - 60, now + 3600)
    obj = sys.argv[2] if len(sys.argv) > 2 else OBJECT
    ctype = sys.argv[3] if len(sys.argv) > 3 else "application/gzip"
    data = open(sys.argv[1], "rb").read()
    hdrs = {"host": HOST, "x-cos-acl": "public-read"}
    req = urllib.request.Request(
        "https://%s/%s" % (HOST, obj),
        data=data,
        method="PUT",
        headers={
            "Host": HOST,
            "Authorization": sign(secret_id, secret_key, key_time, obj, hdrs),
            "Content-Type": ctype,
            "x-cos-acl": "public-read",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        print("COS upload:", obj, resp.status, len(data), "bytes", resp.headers.get("ETag"))


if __name__ == "__main__":
    main()
