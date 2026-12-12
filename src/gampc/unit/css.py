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
from gi.repository import Gdk
from gi.repository import Gtk

from ..util import unit


PLAYING_CSS = '''
columnview.song-by-{name} > listview > row > cell.{name}-{value} {{
  font-style: italic;
  font-weight: bold;
}}
'''


def load_playing_css(song, playing_css_provider):
    css = ''
    if 'file' in song:
        css += PLAYING_CSS.format(name='key', value=song['file'].encode().hex())
    if 'Id' in song:
        css += PLAYING_CSS.format(name='Id', value=song['Id'])

    playing_css_provider.load_from_string(css)


class __unit__(unit.Unit):
    def __init__(self, manager):
        super().__init__(manager)
        self.require('persistent')
        self.require('server')

        app_css_provider = Gtk.CssProvider()
        app_css_provider.load_from_string(self.get_app_css())
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), app_css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.unit_persistent.bind_property('dark', app_css_provider, 'prefers-color-scheme', GObject.BindingFlags.SYNC_CREATE, self.color_scheme_transform)
        self.unit_persistent.bind_property('dark', Gtk.Settings.get_default(), 'gtk-interface-color-scheme', GObject.BindingFlags.SYNC_CREATE, self.color_scheme_transform)

        playing_css_provider = Gtk.CssProvider()
        load_playing_css(self.unit_server.ampd_server_properties.current_song, playing_css_provider)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), playing_css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.unit_server.ampd_server_properties.connect('notify::current-song', self.notify_current_song_cb, playing_css_provider)

    @staticmethod
    def notify_current_song_cb(server_properties, pspec, playing_css_provider):
        load_playing_css(server_properties.current_song, playing_css_provider)

    @staticmethod
    def color_scheme_transform(binding, dark):
        return Gtk.InterfaceColorScheme.DARK if dark else Gtk.InterfaceColorScheme.LIGHT

    @staticmethod
    def get_app_css():
        css = ''

        css += '''
        box.logger > box.INFO > .message-icon {
          background-color: @success_color;
          background-image: none;
        }
        box.logger > box.WARNING > .message-icon {
          background-color: @warning_color;
          background-image: none;
        }
        box.logger > box.ERROR > .message-icon {
          background-color: @error_color;
          background-image: none;
        }
        box.logger > box.CRITICAL > .message-icon {
          background-image: none;
          animation:critical-blink 1s linear infinite;
        }

        @keyframes critical-blink{
          0%   {background-color: @error_color;}
          50%  {background-color: @warning_color;}
          100% {background-color: @error_color;}
        }
        '''

        css += '''
        scale > trough > fill {
          background-color: @theme_selected_bg_color;
          border-color: @theme_selected_bg_color;
        }
        '''

        css += '''
        columnview.filter > listview > row {
          background: blue;
          color: white;
        }
        '''

        css += '''
        columnview > listview > row > cell:focus-within > editablelabel {
          border-style: solid;
          border-width: 1px;
          border-radius: 5px;
          border-bottom-color: @borders;
          border-left-color: @borders;
          border-right-color: @borders;
          border-top-color: @borders;
        }
        '''

        # drop_color = 'rgb(38,162,105)' if dark else 'rgb(46,194,126)'
        # drop_color = 'yellow'
        # css += f'''
        #   columnview > listview:drop(active) > row.drop-row {{
        #   border-bottom-color: {drop_color};
        # }}
        # '''
        css += '''
        @media (prefers-color-scheme: light) {
          columnview > listview:drop(active) > row.drop-row {
            border-bottom-color: #2ec27e;
          }
        }
        @media (prefers-color-scheme: dark) {
          columnview > listview:drop(active) > row.drop-row {
            border-bottom-color: #26a269;
          }
        }
        '''

        N = 4
        for d in range(N ** 3):
            colors = [((d // (N ** k)) % N) * 255 / (N - 1) for k in range(3)]
            css += f'''
              columnview > listview > row > cell.duplicate-{d} {{
              background: rgba({colors[0]},{colors[1]},{colors[2]},0.5);
            }}
            '''

        return css
