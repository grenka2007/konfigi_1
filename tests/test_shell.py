import os
import unittest
from unittest.mock import patch

from shell import Shell


class ParserTests(unittest.TestCase):
    def test_environment_and_quotes(self):
        with patch.dict(os.environ, {"DEMO": "two words"}):
            shell = Shell()
            shell.fs.nodes["/two words"] = b"b2s="
            self.assertEqual(shell.execute('cat "$DEMO"'), "ok")

    def test_literal_dollar_and_empty_argument(self):
        from parser import arguments

        with patch.dict(os.environ, {"FOO": "value"}):
            self.assertEqual(arguments(r"""'$FOO' \$FOO "$FOO" ''"""),
                             ["$FOO", "$FOO", "value", ""])

    def test_errors(self):
        for command in ["missing", "exit extra", "ls '"]:
            with self.subTest(command=command), self.assertRaises(ValueError):
                Shell().execute(command)
