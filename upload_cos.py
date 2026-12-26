"""Upload the filtered EPG package to Tencent COS using COS V5 signature (stdlib only)."""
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


def sign(secret_id, secret_key, key_time):
    sign_key = hmac.new(secret_key.encode(), key_time.encode(), hashlib.sha1).hexdigest()
    http_string = "put\n/%s\n\nhost=%s\n" % (OBJECT, HOST)
    http_sha1 = hashlib.sha1(http_string.encode()).hexdigest()
    string_to_sign = "sha1\n%s\n%s\n" % (key_time, http_sha1)
    signature = hmac.new(sign_key.encode(), string_to_sign.encode(), hashlib.sha1).hexdigest()
    return (
        "q-sign-algorithm=sha1&q-ak=%s&q-sign-time=%s&q-key-time=%s"
        "&q-header-list=host&q-url-param-list=&q-signature=%s"
        % (secret_id, key_time, key_time, signature)
    )


def main():
    secret_id = os.environ["TENCENT_SECRETID"]
    secret_key = os.environ["TENCENT_SECRETKEY"]
    now = int(time.time())
    key_time = "%d;%d" % (now - 60, now + 3600)
    data = open(sys.argv[1], "rb").read()
    req = urllib.request.Request(
        "https://%s/%s" % (HOST, OBJECT),
        data=data,
        method="PUT",
        headers={
            "Host": HOST,
            "Authorization": sign(secret_id, secret_key, key_time),
            "Content-Type": "application/gzip",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        print("COS upload:", resp.status, len(data), "bytes", resp.headers.get("ETag"))


if __name__ == "__main__":
    main()
