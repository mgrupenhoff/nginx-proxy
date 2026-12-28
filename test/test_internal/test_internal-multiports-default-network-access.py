def test_path_without_network_access_uses_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]

def test_path_network_access_overrides_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/public/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert "X-network" not in r.headers

def test_container_env_overrides_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" not in r.headers

def test_path_network_access_overrides_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/admin/port")
    assert r.status_code == 200
    assert r.text == "answer from port 84\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]
