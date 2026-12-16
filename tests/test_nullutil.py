"""Offline tests for nullutil's public imports and None handling."""

import unittest
from unittest.mock import Mock

import nullutil
from nullutil import main, q_, q_let, qL7, qq, qq_lazy


class Sample:
    value = 0

    def collect(self, *args, **kwargs):
        return args, kwargs


class PublicImportTests(unittest.TestCase):
    def test_root_imports_match_original_module(self):
        for name in ("qq", "q_", "qL7", "q_let", "qq_lazy"):
            with self.subTest(name=name):
                self.assertIs(getattr(nullutil, name), getattr(main, name))


class CoalescingTests(unittest.TestCase):
    def test_qq_returns_default_only_for_none(self):
        fallback = object()
        self.assertIs(qq(None, fallback), fallback)
        for value in (False, 0, "", [], {}, ()):
            with self.subTest(value=value):
                self.assertIs(qq(value, fallback), value)

    def test_qq_lazy_skips_factory_for_falsy_values(self):
        factory = Mock()
        for value in (False, 0, "", [], {}, ()):
            with self.subTest(value=value):
                self.assertIs(qq_lazy(value, factory), value)
        factory.assert_not_called()

    def test_qq_lazy_calls_factory_once_for_none(self):
        fallback = object()
        factory = Mock(return_value=fallback)
        self.assertIs(qq_lazy(None, factory), fallback)
        factory.assert_called_once_with()

    def test_qq_lazy_propagates_factory_failure(self):
        factory = Mock(side_effect=ValueError("invalid fallback"))
        with self.assertRaisesRegex(ValueError, "invalid fallback"):
            qq_lazy(None, factory)


class MemberAccessTests(unittest.TestCase):
    def test_none_instance_short_circuits(self):
        self.assertIsNone(q_(None, "missing", ["value"]))

    def test_attribute_access_does_not_call_methods(self):
        sample = Sample()
        self.assertEqual(q_(sample, "value"), 0)
        method = q_(sample, "collect")
        self.assertEqual(method, sample.collect)

    def test_method_call_uses_parameter_shape(self):
        sample = Sample()
        for params, expected in (
            ([1, 2], ((1, 2), {})),
            ((1, 2), ((1, 2), {})),
            ({"name": "Ada"}, ((), {"name": "Ada"})),
            (False, ((False,), {})),
            ([None], ((None,), {})),
            ([], ((), {})),
            ({}, ((), {})),
        ):
            with self.subTest(params=params):
                self.assertEqual(q_(sample, "collect", params), expected)

    def test_missing_attribute_and_invalid_call_still_raise(self):
        sample = Sample()
        with self.assertRaises(AttributeError):
            q_(sample, "missing")
        with self.assertRaises(TypeError):
            q_(sample, "value", [])


class ItemAccessTests(unittest.TestCase):
    def test_strict_lookup_preserves_indexing_behavior(self):
        self.assertIsNone(qL7(None, 0))
        self.assertEqual(qL7([1, 2], -1), 2)
        self.assertEqual(qL7([1, 2], slice(1, None)), [2])
        self.assertIs(qL7({"enabled": False}, "enabled"), False)
        with self.assertRaises(KeyError):
            qL7({}, "missing")
        with self.assertRaises(IndexError):
            qL7([], 0)

    def test_default_covers_none_collection_and_missing_items(self):
        marker = object()
        for collection, index in ((None, 0), ({}, "missing"), ([], 0), ([1], -2)):
            with self.subTest(collection=collection, index=index):
                self.assertIs(qL7(collection, index, default=marker), marker)
        self.assertIsNone(qL7({}, "missing", default=None))

    def test_default_does_not_replace_present_items(self):
        for item in (None, False, 0, "", []):
            with self.subTest(item=item):
                self.assertIs(qL7([item], 0, default="fallback"), item)

    def test_default_does_not_hide_other_errors(self):
        class BrokenCollection:
            def __getitem__(self, index):
                raise RuntimeError("cannot read item")

        with self.assertRaises(TypeError):
            qL7([1], "wrong index type", default="fallback")
        with self.assertRaisesRegex(RuntimeError, "cannot read item"):
            qL7(BrokenCollection(), 0, default="fallback")


class ConditionalEvaluationTests(unittest.TestCase):
    def test_let_passes_arguments_in_their_original_shape(self):
        for params, args, kwargs in (
            ([0, False], (0, False), {}),
            ((0, False), (0, False), {}),
            ({"text": "", "count": 0}, (), {"text": "", "count": 0}),
            (False, (False,), {}),
            ([], (), {}),
            ({}, (), {}),
        ):
            with self.subTest(params=params):
                result = object()
                expression = Mock(return_value=result)
                self.assertIs(q_let(params, expression), result)
                expression.assert_called_once_with(*args, **kwargs)

    def test_let_does_not_call_expression_if_any_argument_is_none(self):
        expression = Mock()
        for params in (None, [0, None], (None, False), {"present": 0, "missing": None}):
            with self.subTest(params=params):
                self.assertIsNone(q_let(params, expression))
        expression.assert_not_called()

    def test_let_propagates_expression_failure(self):
        expression = Mock(side_effect=ValueError("invalid expression"))
        with self.assertRaisesRegex(ValueError, "invalid expression"):
            q_let(0, expression)
