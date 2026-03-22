# Qualitative Examples: Command Patterns by Step Band

These examples are extracted from `messages` in the JSON traces by pairing terminal ActionEvents with their ObservationEvent outputs. For each example, outputs are truncated to a few lines.

## Early (steps 1-50)

### hydra nested delete (func_pm_op_change_const)

- File: `all_steps/step_16/train/facebookresearch__hydra.0f03eb60.func_pm_op_change_const__0nodiv6q_3.json`
- Pattern: Discovery-heavy start with explicit file search and size checks before chunked reads.
- Commands and tool results:
  - `rg "~x\.y" -t py --line-number`

```text
tests/test_config_loader.py
730:        param({"x": {"y": 10}}, ["~x.y"], {"x": {}}, id="delete"),
731:        param({"x": {"y": 10}}, ["~x.y=10"], {"x": {}}, id="delete_strict"),
735:        param({"x": {"y": 10}}, ["~x.y"], {"x": {}}, id="delete"),
...
```
  - `find . -name "*overrides_parser*" -type f`

```text
./tests/test_overrides_parser.py
./hydra/core/override_parser/overrides_parser.py
```
  - `find . -name "*config_loader_impl*" -type f`

```text
./hydra/_internal/config_loader_impl.py
```
  - `wc -l ./hydra/core/override_parser/overrides_parser.py`

```text
129 ./hydra/core/override_parser/overrides_parser.py
```
  - `wc -l ./hydra/_internal/config_loader_impl.py`

```text
608 ./hydra/_internal/config_loader_impl.py
```
  - `sed -n '1,100p' ./hydra/core/override_parser/overrides_parser.py`

```text
# Copyright (c) Facebook, Inc. and its affiliates. All Rights Reserved
import sys
from typing import Any, List, Optional
from omegaconf.vendor.antlr4.error.Errors import (
...
```
  - `sed -n '1,100p' ./hydra/_internal/config_loader_impl.py`

```text
# Copyright (c) Facebook, Inc. and its affiliates. All Rights Reserved
import copy
import os
import re
...
```

### oauthlib endpoint wiring (combine_module)

- File: `all_steps/step_2/train/oauthlib__oauthlib.1fd52536.combine_module__9wqu4lhu_3.json`
- Pattern: Long discovery chain with rg+grep pipelines and find+grep sweeps; several rg --files errors appear in tool output.
- Commands and tool results:
  - `rg -t py 'AuthorizationEndpoint' | grep 'oauthlib/oauth1/rfc5849/endpoints'`

```text
oauthlib/oauth1/rfc5849/endpoints/authorization.py:class AuthorizationEndpoint(BaseEndpoint):
oauthlib/oauth1/rfc5849/endpoints/authorization.py:            >>> from oauthlib.oauth1 import AuthorizationEndpoint
oauthlib/oauth1/rfc5849/endpoints/authorization.py:            >>> endpoint = AuthorizationEndpoint(your_validator)
oauthlib/oauth1/rfc5849/endpoints/authorization.py:            >>> from oauthlib.oauth1 import AuthorizationEndpoint
...
```
  - `rg -t py 'BaseEndpoint' | grep 'oauthlib/oauth1/rfc5849/endpoints/base.py'`

```text
oauthlib/oauth1/rfc5849/endpoints/base.py:class BaseEndpoint:
```
  - `find . -name '*.py' -type f | grep 'validator.py'`

```text
./oauthlib/oauth2/rfc8628/request_validator.py
./oauthlib/oauth2/rfc6749/request_validator.py
./oauthlib/openid/connect/core/request_validator.py
./oauthlib/oauth1/rfc5849/request_validator.py
...
```
  - `find . -name '*.py' -type f | grep 'request_token.py'`

```text
./oauthlib/oauth1/rfc5849/endpoints/request_token.py
./tests/oauth1/rfc5849/endpoints/test_request_token.py
```
  - `find . -name '*.py' -type f | grep 'response.py'`

```text
(no output)
```
  - `rg -t py 'create_authorization_response' --files`

```text
rg: create_authorization_response: IO error for operation on create_authorization_response: No such file or directory (os error 2)
```
  - `rg -t py '_check_mandatory_parameters' --files`

```text
rg: _check_mandatory_parameters: IO error for operation on _check_mandatory_parameters: No such file or directory (os error 2)
```
  - `rg -t py 'InvalidRequestError' --files`

```text
rg: InvalidRequestError: IO error for operation on InvalidRequestError: No such file or directory (os error 2)
```

### astroid name handling (func_pm_remove_assign)

- File: `all_steps/step_1/train/pylint-dev__astroid.b114f6b5.func_pm_remove_assign__y5fp3f7o_1.json`
- Pattern: Broad repo scan and heavy file sizing; multiple head and chunked sed reads across code and tests.
- Commands and tool results:
  - `find . -name "*.py" -type f`

```text
./doc/conf.py
./script/create_contributor_list.py
./script/test_bump_changelog.py
./script/bump_changelog.py
...
```
  - `rg "_format_args" -t py`

```text
astroid/nodes/node_classes.py
833:                _format_args(
843:                _format_args(
856:                _format_args(
...
```
  - `rg "NameError" -t py`

```text
astroid/exceptions.py
278:    """Raised when a name lookup fails, corresponds to NameError.
tests/test_lookup.py
870:            except NameError as e:
...
```
  - `wc -l astroid/nodes/node_classes.py`

```text
5553 astroid/nodes/node_classes.py
```
  - `wc -l astroid/nodes/_base_nodes.py`

```text
676 astroid/nodes/_base_nodes.py
```
  - `wc -l astroid/nodes/utils.py`

```text
14 astroid/nodes/utils.py
```
  - `wc -l astroid/nodes/scoped_nodes/scoped_nodes.py`

```text
2904 astroid/nodes/scoped_nodes/scoped_nodes.py
```
  - `wc -l tests/test_scoped_nodes.py`

```text
2860 tests/test_scoped_nodes.py
```
  - `head -n 100 astroid/nodes/node_classes.py`

```text
# Licensed under the LGPL: https://www.gnu.org/licenses/old-licenses/lgpl-2.1.en.html
# For details: https://github.com/pylint-dev/astroid/blob/main/LICENSE
# Copyright (c) https://github.com/pylint-dev/astroid/blob/main/CONTRIBUTORS.txt
"""Module for some node classes. More nodes in scoped_nodes.py"""
...
```
  - `head -n 100 astroid/nodes/scoped_nodes/scoped_nodes.py`

```text
# Licensed under the LGPL: https://www.gnu.org/licenses/old-licenses/lgpl-2.1.en.html
# For details: https://github.com/pylint-dev/astroid/blob/main/LICENSE
# Copyright (c) https://github.com/pylint-dev/astroid/blob/main/CONTRIBUTORS.txt
"""
...
```

## Mid (steps 200-250)

### gpxpy time fill (func_pm_op_change_const)

- File: `all_steps/step_201/train/tkrajina__gpxpy.09fc46b3.func_pm_op_change_const__f9v9bf5d_0.json`
- Pattern: Tight 3-command flow: targeted rg, size check, then a single large sed range.
- Commands and tool results:
  - `rg 'fill_time_data_with_regular_intervals' -t py`

```text
test.py
3400:        gpx.fill_time_data_with_regular_intervals(start_time=start_time, end_time=end_time)
3416:        gpx.fill_time_data_with_regular_intervals(start_time=start_time, time_delta=time_delta, end_time=end_time)
3432:        gpx.fill_time_data_with_regular_intervals(start_time=start_time, time_delta=time_delta)
...
```
  - `wc -l gpxpy/gpx.py`

```text
2751 gpxpy/gpx.py
```
  - `sed -n '2000,2751p' gpxpy/gpx.py`

```text
self.author_name: Optional[str] = None
        self.author_email: Optional[str] = None
        self.author_link: Optional[str] = None
        self.author_link_text: Optional[str] = None
...
```

### django-money fields (combine_module)

- File: `all_steps/step_200/train/django-money__django-money.835c1ab8.combine_module__jz8djnqa_0.json`
- Pattern: Focused rg hit followed by a large sed read; no separate find or wc steps.
- Commands and tool results:
  - `rg "MoneyField" -t py`

```text
djmoney/forms/fields.py
11:__all__ = ("MoneyField",)
14:class MoneyField(MultiValueField):
djmoney/models/fields.py
...
```
  - `sed -n '1,1000p' djmoney/models/fields.py`

```text
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import DecimalValidator
from django.db import models
...
```

### sunpy timeseries (func_pm_remove_assign)

- File: `all_steps/step_200/train/sunpy__sunpy.f8edfd5c.func_pm_remove_assign__6v8m5mfd_0.json`
- Pattern: rg + wc + single large sed; size check retained but fewer chunked reads.
- Commands and tool results:
  - `rg "_repr_html_" -t py`

```text
sunpy/map/mapsequence.py
111:    def _repr_html_(self):
120:        repr_list = [f"<div style='display: none' index={i}>{m._repr_html_()}</div>"
246:            print(seq._repr_html_())
...
```
  - `wc -l sunpy/timeseries/timeseriesbase.py`

```text
897 sunpy/timeseries/timeseriesbase.py
```
  - `sed -n '1,800p' sunpy/timeseries/timeseriesbase.py`

```text
"""
This module provides `sunpy.timeseries.GenericTimeSeries` which all other
`sunpy.timeseries.TimeSeries` classes inherit from.
"""
...
```

## Late (steps 380-430)

### pdfplumber layout (func_pm_op_change_const)

- File: `all_steps/step_380/train/jsvine__pdfplumber.02ff4313.func_pm_op_change_const__8y6o4b8o_0.json`
- Pattern: rg to identify files, then large sed reads in two files (no wc/head).
- Commands and tool results:
  - `rg "layout" -t py`

```text
pdfplumber/cli.py
114:                print(page.extract_text(layout=True))
pdfplumber/page.py
20:from pdfminer.layout import (
...
```
  - `sed -n '1,700p' pdfplumber/utils/text.py`

```text
import inspect
import itertools
import logging
import re
...
```
  - `sed -n '1,700p' pdfplumber/page.py`

```text
import numbers
import re
from functools import lru_cache
from typing import (
...
```

### starlette CORS (combine_module)

- File: `all_steps/step_380/train/encode__starlette.db5063c2.combine_module__ibn5huue_0.json`
- Pattern: Minimal discovery with rg and one large sed read of target module.
- Commands and tool results:
  - `rg "CORSMiddleware" -t py`

```text
tests/middleware/test_cors.py
3:from starlette.middleware.cors import CORSMiddleware
20:                CORSMiddleware,
81:                CORSMiddleware,
...
```
  - `sed -n '1,400p' starlette/middleware/cors.py`

```text
from __future__ import annotations
import functools
import re
import typing
...
```

### freezegun stop (func_pm_remove_assign)

- File: `all_steps/step_381/train/spulec__freezegun.5f171db0.func_pm_remove_assign__qwl9nfwt_0.json`
- Pattern: rg then large contiguous sed reads across the file; no size checks.
- Commands and tool results:
  - `rg "stop" -t py`

```text
freezegun/api.py
163:    # Means stop() has already been called, so we can now return the real time
641:                self.stop()
649:                self.stop()
...
```
  - `sed -n '1,500p' freezegun/api.py`

```text
from . import config
from ._async import wrap_coroutine
import asyncio
import copyreg
...
```
  - `sed -n '501,1000p' freezegun/api.py`

```text
class TickingDateTimeFactory:
    def __init__(self, time_to_freeze: datetime.datetime, start: datetime.datetime):
        self.time_to_freeze = time_to_freeze
        self.start = start
...
```
