# The HTML list: why each unusual thing is on it or off it

Status: draft, beside [std6-plugin-views.md](std6-plugin-views.md) §4.4. The
list is [`tools/ui_plugin_html_list.json`](../tools/ui_plugin_html_list.json):
elements and attributes in the form of the browser's Sanitizer API, and two
parts which that API ignores: `values`, and `styles`, the at-rules and the
functions a view's style sheet may use. `url` is not one of them.

The rule for the list is short: it holds what shows text, tables, pictures and
drawings, and one way to press. Anything that loads, types, moves the person
elsewhere or stands above the page is off it.

## On it, with a reason

| On the list | Why |
| --- | --- |
| `id` | Labels need it (`aria-labelledby`), and the host keeps the person's place by it. In a shadow root it cannot hide the page's own names |
| `class` | The kit's parts are classes. A style cannot reach the page from the shadow root |
| `role`, `aria-*` | A view must work with a screen reader |
| `tabindex`, `0` or `-1` | Something that scrolls has to take the focus. A higher number would come before the page's own controls |
| `data-state` | The one state the kit's styles read. Other `data-` attributes could be read by the host's code, so each is named |
| `data-tehas-action`, `data-tehas-args` on `button` | The one way to press |
| `data-tehas-path` on `a` | A link to another path of the same view |
| `href` on `a`, an `https` address | The host shows the address and opens it in a new tab |
| `src` on `img`, a file of the view's own | The host turns the name into the file's address |
| `details` with `name` and `open` | Opening a part needs no script |
| `meter`, `progress` | A bar with no style of its own |
| The svg shapes and `text` | Charts |
| `fill`, `stroke` | A colour by name or number, or a variable of the theme. Nothing with another bracket: a colour may be an address (below) |

## Off it, with a reason

| Off the list | Why |
| --- | --- |
| `script`, every `on…` attribute, `iframe`, `object`, `embed` | They run code |
| `base`, `meta`, `link`, `form` and its attributes | They send the person or their data elsewhere |
| `input`, `textarea`, `select`, `label`, `contenteditable` | A place to type could ask for a password in the host's name |
| `style`, as element or attribute | The style sheet is an output of its own, with a check of its own |
| `popover`, `popovertarget`, `command`, `commandfor`, `dialog` | They put a box above the whole page with no script. The clip does not hold it |
| `autofocus` | It takes the focus from where the person is |
| `srcset`, `picture`, `video`, `audio`, `source` | They load from more addresses than one check sees |
| `target`, `ping`, `download` on `a` | The host decides how a link opens. `ping` sends a request |
| `slot`, `part`, `is`, elements with a hyphen | They reach another part's tree, or make one of the host's elements |
| `template`, `noscript`, `math` | A second reading can turn their text into elements |
| `main` | A page has one, and it is the host's |
| In svg: `a`, `use`, `image`, `foreignObject`, `style`, `animate`, `set` | They link, load, hold HTML, or write attributes after the cleaning |
| In svg: `title` | HTML inside it is read as HTML. Use `role="img"` with `aria-label` |
| In svg: `defs`, `marker`, gradients, filters | They are used through `url()`, which is refused |

## Values

The Sanitizer API looks at names, and at little else. It keeps
`href="data:…"`, `src="/sign-out"` and `fill="url(/anything)"`. DOMPurify keeps
the last two. A browser fetches an address in `fill` or `stroke`, with the
person's cookies when it is the host's own (seen in Chrome 159, Firefox 162
and WebKit 27.2 on 2026-12-27).

So `values` gives, for some attributes, the pattern the whole value must
match. The host reads it after the cleaner, and removes an attribute that does
not match. A pattern is one that Python and JavaScript read alike.

DOMPurify also takes names without their namespace, so it keeps an `a` inside
an svg. The host's reading of what is left goes by namespace and name.

## The hostile documents

[`tools/ui_plugin_hostile.json`](../tools/ui_plugin_hostile.json) has a document
for each way in that we know of, with its reason and the text that may be left.
[`tools/ui_plugin_hostile.mjs`](../tools/ui_plugin_hostile.mjs) runs them in a
page through a host's own cleaning. A host MUST pass them in every browser it
supports. A new way in is a new document, in the same change as the fix.
