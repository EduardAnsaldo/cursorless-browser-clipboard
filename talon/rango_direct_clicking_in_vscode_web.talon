# Click a Rango hint by saying only its letters. Copied from rango-talon, as in
# rango_in_vscode_web.talon. With the cursor in the editor, Rango types the
# letters instead.
tag: user.vscode_web
and tag: user.rango_direct_clicking
and not tag: user.rango_explicit_clicking
and not tag: user.rango_explicit_clicking_forced
tag: user.vscode_web
and tag: user.rango_direct_clicking_forced
-

^<user.rango_direct_clicking_target>$: user.rango_direct_click_element(rango_direct_clicking_target)
