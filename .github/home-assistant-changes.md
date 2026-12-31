This repository is a Copier template for custom integrations of Home Assistant.
What an integration gets is in `template/`, with the questions in `copier.yml`
and the text shared by several templates in `includes/`.

Report what the template should do: change the generated code, tests,
translations, documentation, workflows, `scripts/demo/` or guides, or add
something which new integrations should start with. A change which only concerns
what the sample integration does not have, such as a platform which it lacks, is
left out, unless a guide or a rule of the template should mention it.

Some names in `template/` contain Jinja, such as
`{% if french_docs %}en{% endif %}`: copy them exactly, each `%` included. For
each change, search the text of all of `template/` for what it replaces or
renames, such as a product name, and list every file found, so that no page is
left out because its name is unusual.
