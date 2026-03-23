import re
from django_hosts import patterns, host

host_patterns = patterns(
    "",
    host(re.sub(r"_", r"-", r"arches_image"), "arches_image.urls", name="arches_image"),
)
