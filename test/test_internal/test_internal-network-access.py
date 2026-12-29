import pytest


@pytest.mark.parametrize("host,port", [
    ("invalid.nginx-proxy.example", 81),
    ("case.nginx-proxy.example", 82),
    ("multihost-a.nginx-proxy.example", 85),
    ("multihost-b.nginx-proxy.example", 85),
])
def test_invalid_network_access_falls_back_to_external(docker_compose, nginxproxy, host, port):
    r = nginxproxy.get(f"http://{host}/port")
    assert r.status_code == 200
    assert r.text == f"answer from port {port}\n"
    assert "X-network" not in r.headers


def test_multiple_containers_with_invalid_network_access_fall_back_to_external(docker_compose, nginxproxy):
    r = nginxproxy.get("http://plural.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 83\n", "answer from port 84\n")
    assert "X-network" not in r.headers


@pytest.mark.parametrize("url,ports", [
    ("http://conflict.nginx-proxy.example/port", (86, 87)),
    ("http://multiports-conflict.nginx-proxy.example/shared/port", (94, 95)),
    ("http://vpath-conflict.nginx-proxy.example/api/port", (96, 97)),
    ("http://conflict-multi.nginx-proxy.example/port", (100, 101, 102, 103)),
    ("http://dup-conflict.nginx-proxy.example/port", (104, 105)),
])
def test_conflicting_network_access_uses_internal(docker_compose, nginxproxy, url, ports):
    expected = tuple(f"answer from port {port}\n" for port in ports)
    r = nginxproxy.get(url)
    assert r.status_code == 200
    assert r.text in expected
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_invalid_network_access_ignored_next_to_valid_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://mixed.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 88\n", "answer from port 89\n")
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_agreeing_internal_containers_are_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://agree.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 90\n", "answer from port 91\n")
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_path_network_access_overrides_conflicting_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://override.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 92\n", "answer from port 93\n")
    assert "X-network" not in r.headers


@pytest.mark.parametrize("path,port,internal", [
    ("private", 98, True),
    ("public", 99, False),
])
def test_different_paths_on_same_host_do_not_conflict(docker_compose, nginxproxy, path, port, internal):
    r = nginxproxy.get(f"http://vpath-separate.nginx-proxy.example/{path}/port")
    assert r.status_code == 200
    assert r.text == f"answer from port {port}\n"
    if internal:
        assert "X-network" in r.headers
        assert "internal" == r.headers["X-network"]
    else:
        assert "X-network" not in r.headers


def test_network_access_warnings(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert conf.count("WARNING: NETWORK_ACCESS must be") == 6
    assert conf.count("WARNING: conflicting NETWORK_ACCESS") == 5
    assert conf.count("WARNING: DEFAULT_NETWORK_ACCESS must be") == 0
    assert conf.count("WARNING: network_access must be") == 0
    assert 'got "intranet" on this container: na-invalid.' in conf
    assert 'got "Internal" on this container: na-case.' in conf
    assert 'got "bogus" on those containers: na-plural-a, na-plural-b.' in conf
    assert 'got "multihost-bad" on this container: na-multihost.' in conf
    assert 'got "mixed-bad" on this container: na-mixed-invalid.' in conf
    assert 'got "conflict-bad" on this container: na-conflict-multi-inv.' in conf
    assert (
        'for conflict.nginx-proxy.example/: '
        '"internal" on na-conflict-internal; "external" on na-conflict-external.'
    ) in conf
    assert (
        'for multiports-conflict.nginx-proxy.example/shared: '
        '"internal" on na-mp-conflict-internal; "external" on na-mp-conflict-external.'
    ) in conf
    assert (
        'for vpath-conflict.nginx-proxy.example/api: '
        '"internal" on na-vpath-conflict-internal; "external" on na-vpath-conflict-external.'
    ) in conf
    assert (
        'for conflict-multi.nginx-proxy.example/: '
        '"internal" on na-conflict-multi-a, na-conflict-multi-b; '
        '"external" on na-conflict-multi-ext.'
    ) in conf
    assert (
        'for dup-conflict.nginx-proxy.example/: '
        '"internal" on na-dup-internal; "external" on na-dup-external.'
    ) in conf
