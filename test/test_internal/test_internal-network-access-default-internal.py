import pytest


@pytest.mark.parametrize("url,port", [
    ("http://invalid.nginx-proxy.example/port", 81),
    ("http://empty.nginx-proxy.example/port", 82),
    ("http://multiports-invalid.nginx-proxy.example/port", 88),
    ("http://multiports-invalid.nginx-proxy.example/other/port", 89),
])
def test_invalid_or_empty_falls_back_to_default_internal(docker_compose, nginxproxy, url, port):
    r = nginxproxy.get(url)
    assert r.status_code == 200
    assert r.text == f"answer from port {port}\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_valid_external_overrides_default_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://external.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" not in r.headers


@pytest.mark.parametrize("host,ports", [
    ("mixed-external.nginx-proxy.example", (84, 85)),
    ("empty-external.nginx-proxy.example", (86, 87)),
])
def test_invalid_or_empty_next_to_valid_external_is_external(docker_compose, nginxproxy, host, ports):
    expected = tuple(f"answer from port {port}\n" for port in ports)
    r = nginxproxy.get(f"http://{host}/port")
    assert r.status_code == 200
    assert r.text in expected
    assert "X-network" not in r.headers


def test_only_invalid_network_access_is_reported(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert conf.count("WARNING: NETWORK_ACCESS must be") == 2
    assert conf.count("WARNING: conflicting NETWORK_ACCESS") == 0
    assert conf.count("WARNING: DEFAULT_NETWORK_ACCESS must be") == 0
    assert conf.count("WARNING: network_access must be") == 0
    assert (
        'got "intranet" on those containers: '
        'na-default-invalid, na-default-mixed-invalid.'
    ) in conf
    assert 'got "bogus" on this container: na-default-multiports-invalid.' in conf
