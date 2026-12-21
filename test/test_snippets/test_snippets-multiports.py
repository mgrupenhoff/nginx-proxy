def test_multiports_path_override_replaces_container_snippets(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multi.nginx-proxy.example/override/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert r.headers.get("X-Snippet-Two") == "two"
    assert "X-Snippet-One" not in r.headers


def test_multiports_path_inherits_container_snippets(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multi.nginx-proxy.example/inherit/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert r.headers.get("X-Snippet-One") == "one"
    assert "X-Snippet-Two" not in r.headers


def test_multiports_empty_snippets_disables_container_snippets(docker_compose, nginxproxy):
    r_inherit = nginxproxy.get("http://multi.nginx-proxy.example/inherit/port")
    assert r_inherit.status_code == 200
    assert r_inherit.headers.get("X-Snippet-One") == "one"

    r_none = nginxproxy.get("http://multi.nginx-proxy.example/none/port")
    assert r_none.status_code == 200
    assert r_none.text == "answer from port 83\n"
    assert "X-Snippet-One" not in r_none.headers
    assert "X-Snippet-Two" not in r_none.headers

    conf = nginxproxy.get_conf().decode()
    assert not any(
        "WARNING:" in line and "multi.nginx-proxy.example" in line
        for line in conf.splitlines()
    )
