import re


def test_single_snippet_and_container_without_snippets(docker_compose, nginxproxy):
    r = nginxproxy.get("http://single.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert r.headers.get("X-Snippet-One") == "one"
    assert "X-Snippet-Two" not in r.headers

    r_none = nginxproxy.get("http://none.nginx-proxy.example/port")
    assert r_none.status_code == 200
    assert r_none.text == "answer from port 83\n"
    assert "X-Snippet-One" not in r_none.headers
    assert "X-Snippet-Two" not in r_none.headers

    conf = nginxproxy.get_conf().decode()
    assert not any(
        "WARNING:" in line and "none.nginx-proxy.example" in line
        for line in conf.splitlines()
    )


def test_multiple_snippets_with_whitespace_and_order(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiple.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert r.headers.get("X-Snippet-One") == "one"
    assert r.headers.get("X-Snippet-Two") == "two"

    conf = nginxproxy.get_conf().decode()
    match = re.search(
        r"server_name multiple\.nginx-proxy\.example;.*?location / \{(.*?)\}",
        conf,
        re.S,
    )
    assert match is not None
    location_body = match.group(1)
    idx_one = location_body.index("include /etc/nginx/snippets/one.conf;")
    idx_two = location_body.index("include /etc/nginx/snippets/two.conf;")
    idx_proxy_pass = location_body.index("proxy_pass ")
    assert idx_one < idx_two < idx_proxy_pass


def test_missing_snippet_warns_and_skips(docker_compose, nginxproxy):
    r = nginxproxy.get("http://missing.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 84\n"
    assert r.headers.get("X-Snippet-One") == "one"
    assert "X-Snippet-Two" not in r.headers

    conf = nginxproxy.get_conf().decode()
    assert "include /etc/nginx/snippets/does-not-exist.conf;" not in conf
    assert any(
        line.startswith("# /!\\ WARNING:")
        and '"does-not-exist"' in line
        and "missing.nginx-proxy.example" in line
        and "/" in line
        for line in conf.splitlines()
    )


def test_invalid_snippet_name_warns_and_skips(docker_compose, nginxproxy):
    r = nginxproxy.get("http://invalid.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 85\n"
    assert r.headers.get("X-Snippet-Two") == "two"
    assert "X-Snippet-One" not in r.headers

    conf = nginxproxy.get_conf().decode()
    assert "include /etc/nginx/snippets/../one.conf;" not in conf
    lines = conf.splitlines()
    assert any(
        line.startswith("# /!\\ WARNING:")
        and '"../one"' in line
        and "invalid.nginx-proxy.example" in line
        and "/" in line
        for line in lines
    )
    assert any(
        line.startswith("# /!\\ WARNING:")
        and '"bad\\nline"' in line
        and "invalid.nginx-proxy.example" in line
        and "/" in line
        for line in lines
    )


def test_snippets_per_virtual_path(docker_compose, nginxproxy):
    r_one = nginxproxy.get("http://vpath.nginx-proxy.example/one/port")
    assert r_one.status_code == 200
    assert r_one.text == "answer from port 86\n"
    assert r_one.headers.get("X-Snippet-One") == "one"
    assert "X-Snippet-Two" not in r_one.headers

    r_none = nginxproxy.get("http://vpath.nginx-proxy.example/none/port")
    assert r_none.status_code == 200
    assert r_none.text == "answer from port 87\n"
    assert "X-Snippet-One" not in r_none.headers
    assert "X-Snippet-Two" not in r_none.headers
