"""Graphical Asynchronous Music Player Client."""

# Copyright (C) Itaï BEN YAACOV
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.


from gi.repository import GObject
from gi.repository import Gtk

import logging

from ..util import cleanup
from ..util import unit

from . import mixins


class Handler(logging.Handler, GObject.Object):
    __gsignals__ = {
        'emit': (GObject.SIGNAL_RUN_FIRST, None, (object,)),
    }

    def __init__(self):
        logging.Handler.__init__(self)
        GObject.Object.__init__(self)

    def emit(self, record):
        GObject.Object.emit(self, 'emit', record)


class LogWidget(cleanup.CleanupSignalMixin, Gtk.ScrolledWindow):
    def __init__(self, handler):
        self.box = Gtk.Box(hexpand=True, vexpand=True, orientation=Gtk.Orientation.VERTICAL)
        super().__init__(child=self.box)
        self.box.add_css_class('logger')

        self.connect_clean(handler, 'emit', self.handler_emit_cb)
        self.connect_clean(self.get_vadjustment(), 'changed', self.adjustment_changed_cb)

    def handler_emit_cb(self, handler, record):
        message = Gtk.Box()
        message.add_css_class(record.levelname)

        icon_name = 'dialog-' + \
            ('error' if record.levelname in ('ERROR', 'CRITICAL') else \
             'warning' if record.levelname in ('WAGNING',) else \
             'information')
        icon = Gtk.Image(icon_name=icon_name, css_name='message-icon')
        icon.add_css_class('message-icon')
        message.append(icon)
        message.append(Gtk.Label(selectable=True, label=handler.format(record)))
        self.box.append(message)

    def adjustment_changed_cb(self, adjustment):
        adjustment.set_value(adjustment.get_upper())


class __unit__(mixins.UnitComponentMixin, unit.Unit):
    TITLE = _("View log")
    KEY = '8'

    def __init__(self, manager):
        super().__init__(manager)
        self.handler = Handler()
        self.handler.setFormatter(logging.Formatter(fmt='%(asctime)s %(levelname)s: %(name)s: %(message)s (%(pathname)s %(lineno)d)'))
        logging.getLogger().addHandler(self.handler)

    def cleanup(self):
        logging.getLogger().removeHandler(self.handler)
        super().cleanup()

    def new_widget(self):
        return LogWidget(self.handler)
