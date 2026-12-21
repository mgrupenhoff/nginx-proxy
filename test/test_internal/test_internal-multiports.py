def test_path_network_access_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/internal/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]

def test_path_without_network_access_uses_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/default/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert "X-network" not in r.headers

def test_only_invalid_path_network_access_is_reported(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert conf.count("network_access must be") == 2
    assert 'got "intranet" for multiports.nginx-proxy.example/invalid' in conf
    assert 'got "false" for multiports-env.nginx-proxy.example/false' in conf

def test_invalid_path_network_access_falls_back_to_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/invalid/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" not in r.headers

def test_invalid_path_network_access_falls_back_to_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/false/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]

def test_path_without_network_access_uses_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]

def test_path_network_access_overrides_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/external/port")
    assert r.status_code == 200
    assert r.text == "answer from port 84\n"
    assert "X-network" not in r.headers
