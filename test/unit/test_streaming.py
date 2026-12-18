import json
import os
import sys

from ansible_runner.streaming import Processor, Worker


class TestProcessor:

    def test_artifact_dir_with_int_ident(self, tmp_path):
        kwargs = {
            'private_data_dir': str(tmp_path),
            'ident': 123,
        }
        p = Processor(**kwargs)
        assert p.artifact_dir == os.path.join(kwargs['private_data_dir'],
                                              'artifacts',
                                              str(kwargs['ident']))


class TestWorker:

    def test_output_defaults_to_stdout(self, tmp_path, monkeypatch):
        monkeypatch.delenv('ANSIBLE_RUNNER_OUTPUT_FILE', raising=False)
        w = Worker(private_data_dir=str(tmp_path))
        assert w._output is sys.stdout.buffer

    def test_output_file_env_var(self, tmp_path, monkeypatch):
        output_file = tmp_path / 'stdout.bin'
        monkeypatch.setenv('ANSIBLE_RUNNER_OUTPUT_FILE', str(output_file))

        w = Worker(private_data_dir=str(tmp_path))
        assert w._output is not sys.stdout.buffer

        w.status_handler({'status': 'starting'}, None)
        w.event_handler({'event': 'keepalive', 'counter': 0, 'uuid': 0})
        w._output.close()

        lines = [json.loads(line) for line in output_file.read_bytes().splitlines()]
        assert {'status': 'starting'} in lines
        assert {'event': 'keepalive', 'counter': 0, 'uuid': 0} in lines
