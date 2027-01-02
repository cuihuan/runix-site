"""Content for the cross-cutting pages: /solutions and the six audience pages,
the Agents layer hub (/agents) and the roadmap (/roadmap).

tools/build_solutions.py renders them. Every statement here is written from what
the product pages, the docs and the legal pages already say; statuses come from
tools/stack.py at render time. No customer names, no numbers, no certifications,
no dates in the roadmap's forward-looking half (the shipped list carries the
dates the site already publishes).
"""

SOLUTIONS = [{'key': 'platform-teams',
  'slug': 'for-platform-teams',
  'name': 'Platform teams',
  'title': 'For Platform Teams: One Endpoint for Every Model | Runix',
  'description': 'How platform teams use Runix Router for key custody, per-key limits and usage by '
                 'key, and Runix FS where training data lives in object storage.',
  'h1': ['One endpoint for every model,', 'with the controls your team owns'],
  'short_sub': 'Centralise provider keys, per-key budgets and USD billing behind one OpenAI-compatible API, with cached S3 file mounts for GPUs.',
  'sub': "For the team that owns the integration between the company's products and the model providers. "
         'Runix Router puts one OpenAI-compatible endpoint in front of every provider, with key custody, '
         'per-key limits and usage by key beneath it. Where training or inference data lives in object storage, '
         'Runix FS gives the GPUs a file system over the bucket.',
  'situation': [['Every team holds its own provider keys',
                 'Provider keys end up in repositories, CI variables and notebooks, one per team. Nobody can '
                 'say which key spent what, and revoking one means a redeploy. The platform team is asked to '
                 'fix this without breaking the teams that depend on it.'],
                ['Every provider is integrated differently',
                  'Each provider has its own API, SDK, keys and invoice, and every team that calls one builds '
                  'its own integration. Nobody sees total spend in one place, and moving a product to another '
                  'model is a code change instead of a configuration change.'],
                ['The GPUs wait on the bucket',
                 'Training and inference data sits in object storage because that is where it is cheap. Jobs '
                 'then read it object by object, each framework with its own client for the same bucket, and '
                 'the GPUs wait while the data arrives.']],
  'stack': [['router',
             'One OpenAI-compatible endpoint in front of every provider, with keys held centrally: each key '
             'carries its quota, expiry, allowed models and IP allowlist, changed without a redeploy. '
              'Every call is logged with its model, tokens and cost, and billed in USD on one statement.'],
            ['fs',
             'Where training or inference data lives in S3-compatible object storage, Runix FS mounts the '
             'bucket as a file system through FUSE, a Hadoop-compatible client or the Kubernetes CSI driver, '
             'with memory, SSD and HDD cache tiers on the workers. It runs in your own cloud account; the '
             'bucket keeps its layout and stays independently readable.']],
  'path': [['Tell us what you are building',
            'Send the models you call, the expected volume and what you need from the contract. Router accounts '
             'are opened by our team: a person replies within one business day and sets the account '
             'up.'],
           ['Evaluate before you pay',
            'Evaluation credits for Router are issued on request, with full functionality and no card '
            'required. Each key carries its own quota, limits and allowed models, and billing is itemised, '
            'so what each team spends is visible from the first request.'],
           ['Scope FS per deployment',
            'If the GPUs read from object storage, Runix FS is sized and deployed with you in your own AWS, '
            'Google Cloud or Azure account, and quoted per deployment during early access.']],
  'writing': [['Data terms',
               'Content sent through Runix Router is processed to serve the request and never used for '
               'training. Operational metadata is kept for billing and support.'],
              ['Contracting and billing',
               'You contract with Runix AI Inc (US) or Runix Cloud Limited (Hong Kong); an MSA and a DPA are available on request. Billing is '
               'usage-based in USD, itemised, on a prepaid balance or by invoice.'],
              ['Statuses, literally',
               'Runix Router is available, with service levels agreed in the order form and no public uptime '
                'figure. Runix FS is in early access, per deployment, and supported '
               'under contract.']],
  'reading': ['migrating-to-an-llm-gateway-without-downtime', 'streaming-llm-failover', 'per-key-llm-quotas',
              'enterprise-llm-gateways-compared', 'juicefs-alluxio-mountpoint-and-runix-fs', 'why-five-layers'],
  'faq': [['Do we have to change our client code?',
           'Runix Router is OpenAI-compatible: chat completions and model listing, with server-sent events '
           'for streaming, behind an OpenAI-style error envelope with a request id on every response. You '
            'choose a model by its vendor id, and GET /v1/models lists what a key may call.'],
          ['What happens when a provider fails?',
            'The error reaches you in the OpenAI shape, with its HTTP status and a request id, so the retry '
            'logic in your client keeps working. Failover between providers is set up per account where it '
            'is needed, and Reliability says what Router does today.'],
          ['Does Runix FS replace our object storage?',
           'No. In cache mode the bucket is the source of truth and writes pass through; in file-system mode '
           'operations complete in the cluster and then sync to the bucket. Paths map one-to-one to object '
           'keys, so the bucket stays independently readable.']],
  'cta': 'Put one endpoint in front of every provider'},
 {'key': 'model-teams',
  'slug': 'for-model-teams',
  'name': 'Model teams',
  'title': 'For Model Teams: Data, Fine-Tuning and Serving | Runix',
  'description': 'How teams that train or tune models use Runix Data for training sets with provenance, '
                 'Runix Models for open-weight tuning, and Runix FS to keep GPUs fed.',
  'h1': ['Data you can audit,', 'a model you can measure'],
  'short_sub': 'Build provenance-tracked domain datasets, fine-tune open-weight models against your live baseline, and serve them single-tenant.',
  'sub': 'For teams that train or tune models and have to show where the data came from and whether the '
         'result beats what they run today. Runix Data builds training and evaluation sets with provenance '
         'per record. Runix Models fine-tunes open-weight models and serves them single-tenant. Runix FS '
         'reads it all from the bucket you already have.',
  'situation': [['Raw data that nobody can vouch for',
                 'Source material arrives duplicated, half-structured and with no record of its licence. A '
                 'near-duplicate that lands on both sides of a split inflates the score, and nobody notices '
                 'until the model ships. Cleaning it is a project of its own, and the rules differ by '
                 'field.'],
                ['A fine-tune with no baseline',
                 'A tuned model is only worth deploying if it beats the model you run today on your task. '
                 'Without a held-out set and a before-and-after comparison, the decision is a demo and a '
                 'feeling. Licence terms on the base model are checked last, if at all.'],
                ['Training jobs that wait on storage',
                 'The datasets live in object storage because that is where they are cheap to keep. Each '
                 'framework then brings its own way of reading the bucket, and the GPUs idle while the data '
                 'arrives.']],
  'stack': [['data',
             'Training and evaluation data in six domains, code first: every record carries its provenance '
             'and licence, personal data is masked before training and fails closed, and evaluation is split '
             'from training by source. Each delivery comes with a quality report: coverage, duplication, and '
             'what was dropped and why.'],
            ['pipeline',
             'The tooling Runix Data engagements run on: ingest, clean and dedupe, structure, mask, report, '
             'deliver, each stage leaving something you can inspect. Deduplication is exact, near and '
             'semantic, with counts you can check; it is in development with design partners.'],
            ['models',
             'Supervised fine-tuning, LoRA and QLoRA, and preference tuning with DPO on open-weight families '
             'such as Qwen, Llama, Mistral, Gemma and DeepSeek, licence checked first. The result is '
             'evaluated on a held-out set against the model you run today, and served single-tenant behind '
             'an OpenAI-compatible API.'],
            ['fs',
             'A file system over the S3-compatible bucket where the datasets live, mounted through FUSE, a '
             'Hadoop-compatible client or the Kubernetes CSI driver, with memory, SSD and HDD cache tiers. '
             'It runs in your own cloud account and the bucket stays independently readable.']],
  'path': [['Send a sample and the task',
            'A slice of the real data, not a description of it, and what the model has to do with the '
            'result: train on it, be evaluated on it, or both. We reply within one business day.'],
           ['Get a scoped plan and a quote',
            'Data engagements are priced per project or by volume and quoted before any work starts; the '
            'plan says which checks each record has to pass and what we think is not worth doing. Models '
            'engagements are quoted after scoping and before any training starts, with weights and access '
            'set in the contract.'],
           ['Train, evaluate, then serve',
            'Your data trains and evaluates the model you commission, and nothing else. Serving is dedicated '
            'and single-tenant, in your cloud account or on capacity arranged per engagement; Runix FS, if '
            'you use it, is sized and deployed with you.']],
  'writing': [['Data use',
               'The data you provide trains and evaluates the model you commission, and nothing else. Inputs '
               'are data you provide or have the rights to use, or public sources whose licences permit your '
               'use.'],
              ['Weights, access and pricing',
               'Weights and access are set in the engagement contract before training starts. Data is priced '
               'per project or by volume and Models per engagement, both quoted first; an MSA and a DPA are '
               'available on request.'],
              ['Statuses, literally',
               'Runix Data and Runix Models are in early access, by engagement, and Runix FS is in early '
               'access, per deployment. Runix Pipeline is in development with design partners.']],
  'reading': ['ai-data-pipelines', 'did-the-model-change-make-it-worse', 'introducing-runix-fs',
              'gpu-memory-sizing-for-llm-fine-tuning-and-serving', 'synthetic-data-for-llm-training-verification-and-collapse',
              'how-to-read-an-open-weight-model-licence'],
  'faq': [['Do you clean our data or build new data?',
           'Both. Runix Data cleans and structures data you provide or have the rights to use, and builds '
           'task data, such as coding tasks verified by running their tests, to a scope agreed before work '
           'starts.'],
          ['How do you know the tuned model is better?',
           'It is evaluated on a task-specific held-out set, before and after, against the model you run '
           'today. Quantised variants are served only where that evaluation shows quality holds.'],
          ['Which base models can you tune?',
           'Open-weight families whose licences permit your use, for example Qwen, Llama, Mistral, Gemma and '
           'DeepSeek. The licence is checked before any training starts.']],
  'cta': 'Send a sample, and the task the model has to do'},
 {'key': 'engineering-orgs',
  'slug': 'for-engineering-orgs',
  'name': 'Engineering organisations',
  'title': 'For Engineering Organisations: AI Coding, Reviewed | Runix',
  'description': 'How engineering organisations adopt AI coding at scale with Runix Code, in development, '
                 'and Runix Router for model policy, per-key limits and attribution.',
  'h1': ['AI coding rolled out,', 'not smuggled in'],
  'short_sub': 'Govern model policy, quotas and per-developer cost attribution across engineering teams today, with Runix Code cohorts opening by waitlist.',
  'sub': 'For organisations adopting AI coding across many developers and many repositories, where a pile of '
         'personal accounts and no visibility is the current state. Runix Code, waitlist open, is being '
         'built so every change lands as a reviewable diff, with seats, per-key limits and attribution by '
         'developer. Runix Router gives the model calls one policy and one bill.',
  'situation': [['Personal accounts, no visibility',
                 'Developers sign up for assistants on their own, expense them or pay with their own cards, '
                 'and paste code into tools nobody reviewed. The organisation cannot say who uses what, on '
                 'which repositories, or what it costs. Turning that off loses the productivity; leaving it '
                 'on loses the audit.'],
                ['Agents that write without a reviewer',
                 'An agent that edits files silently is faster until the first bad change ships. Review '
                 'habits were built around diffs, and tools that bypass the diff bypass the review. Trust '
                 'has to be earned per change, not granted per tool.'],
                ['One provider key for the whole organisation',
                 'A single shared key means one runaway job empties the budget for everyone, and revoking it '
                 'means a redeploy. Which model serves which repository is decided by whoever wrote the '
                 'config last.']],
  'stack': [['code',
             'An AI coding agent being built for teams: grounded in your repository, with multi-file '
             'implement, refactor and test from one instruction, and every change landing as a reviewable '
             'diff, never a silent write. Seats, per-key limits and usage attribution by developer are part '
             'of the product, not an add-on; it is in development, with the waitlist open.'],
            ['router',
             "Optional in front of the agent's model calls, and useful on its own: one OpenAI-compatible "
             'endpoint with per-key quotas, rate limits and allowed models, revocable without a redeploy. '
             'Usage is billed in USD and itemised, so attribution survives the invoice.']],
  'path': [['Join the waitlist',
            "Tell us the team size, the repositories and what you want an agent to take off the team's "
            'plate. Cohorts are invited in order, and we reply within one business day with where the '
            'product is.'],
           ['Set up seats and policies',
            'Seats, per-key limits and review gates are configured with you. The team plans are set out on '
            'the Code plans page.'],
           ['Put Router in front, if you want one bill',
            'Runix Router accounts are set up after a short intake, with evaluation credits issued on '
            "request. Each key carries its quota, limits and allowed models, so the agent's model calls are "
            'governed the same way as every other call in the organisation.']],
  'writing': [['Data terms',
               'Content sent through Runix Router is processed to serve the request and never used for '
               'training; operational metadata is kept for billing and support. Put Router in front of the '
               'agent and its model calls are covered by the same terms.'],
              ['Contracting and billing',
               'You contract with Runix AI Inc (US) or Runix Cloud Limited (Hong Kong); an MSA and a DPA are available on request. Router billing is '
               'usage-based in USD, itemised, on a prepaid balance or by invoice; Code has team plans, set '
               'out on the Code plans page.'],
              ['Statuses, literally',
               'Runix Code is in development and not generally available; its page describes what is being '
               'built, and waitlist cohorts are invited in order. Runix Router is available, with '
                'service levels agreed in the order form.']],
  'reading': ['llm-cost-attribution', 'llm-api-key-management', 'model-deprecation-without-a-redeploy',
              'enterprise-llm-gateways-compared', 'tracking-and-capping-ai-agent-token-costs', 'ai-agents-by-domain'],
  'faq': [['Can developers use Runix Code today?',
           'No. It is in development and not generally available; the waitlist is open and cohorts are '
           'invited in order. The product page describes what is being built, not a shipped product.'],
          ['Does the agent commit code on its own?',
           'It is designed so that every change lands as a reviewable diff, never a silent write. Your '
           'review process stays where it is.'],
          ['How do we attribute cost to a team?',
           'Runix Code is designed with seats, per-key limits and usage attribution by developer. Runix '
           "Router meters per key, with itemised usage-based billing in USD, so a team's model spend is "
           'attached to its key at call time.']],
  'cta': 'Get your team into an early cohort'},
 {'key': 'studios',
  'slug': 'for-studios',
  'name': 'Studios and creators',
  'title': 'For Studios: Comic Dramas, Script to Episode | Runix',
  'description': 'How studios and creators of serialised visual stories use Runix Comic, an AI studio agent '
                 'in development, from script and storyboard to published episode.',
  'h1': ['A studio for comic dramas,', 'from script to episode'],
  'short_sub': 'Move from script and character sheets to animated episodes and platform cuts in one workflow, with waitlist cohorts now open.',
  'sub': 'For studios and independent creators making serialised visual stories, comic dramas in particular, '
         'where the work is the whole production line and not a single picture. Runix Comic, waitlist open, '
         'is being built around pre-production, production and publishing, as an independent agent with its '
         'own harness. Runix Router is optional in front of its model calls.',
  'situation': [['Characters that drift between scenes',
                 'Image tools generate a panel at a time, and the same character comes back with a different '
                 'face in the next one. Keeping one look across an episode becomes manual work that the '
                 'tools were supposed to remove.'],
                ['Pictures are not an episode',
                 'A comic drama needs a script, an episode plan, storyboards, motion, voice, music and '
                 'subtitles before it is anything a platform will show. Stitching a chain of single-purpose '
                 'tools together is a production job in itself, and each handoff loses something.'],
                ['Publishing is where it breaks down',
                 'Each platform wants its own cut: vertical short videos for one, full episodes for another. '
                 'Re-cutting by hand for every platform is the last step, and the step most often skipped.']],
  'stack': [['comic',
             'An AI studio for comic dramas being built around the whole job: scripts, episode plans, '
             'character sheets that hold across scenes and storyboards in pre-production; styled panels that '
             'keep one look, motion and camera, AI voice-over, music and multi-language subtitles in '
             'production; vertical cuts and full episodes from one project, for the platforms you name. In '
             'development, waitlist open.'],
            ['router',
             "Optional in front of the agent's model calls: one OpenAI-compatible endpoint with keys, quotas "
             'and allowed models beneath it. The agent runs independently of it.']],
  'path': [['Join the waitlist',
            'Tell us what you make and where it is published. Cohorts are invited in order, and we reply '
            'within one business day with where the product is.'],
           ['Bring a script',
            'Cohorts start from a script, so pre-production, from episode plan to storyboard, is tried on '
            'your story and your characters rather than on a demo.'],
           ['Produce and publish from one project',
            'Production and publishing follow the same project: styled panels, motion, voice, music and '
            'subtitles, then vertical cuts and full episodes for the platforms you name.']],
  'writing': [['Data terms',
               "Where Runix Router sits in front of the agent's model calls, content is processed to serve "
               'the request and never used for training, and operational metadata is kept for billing and '
               'support.'],
              ['Contracting',
               'You contract with Runix AI Inc (US) or Runix Cloud Limited (Hong Kong); an MSA and a DPA are available on request. There is no '
               'self-serve signup; accounts are set up after a short intake, and we reply within one '
               'business day.'],
              ['Statuses, literally',
               'Runix Comic is in development and not generally available; its page describes what is being '
               'built, and the waitlist is open. Runix Router is available, with service levels agreed in the order form.']],
  'reading': ['how-to-make-a-comic-drama-with-ai',
              'comic-drama-vs-webtoon-vs-motion-comic',
              'llm-cost-control',
              'ai-agents-by-domain'],
  'faq': [['Is Runix Comic an image generator?',
           'No. It is an AI studio being built around the whole job: writing and boarding the story, '
           'producing the episode, and getting it published, as an independent agent with its own harness.'],
          ['Which platforms can it publish to?',
           'The product is designed to produce vertical short-video cuts and full episodes from one project, '
           'for the platforms you name.'],
          ['When can we use it?',
           'It is in development and not generally available. Join the waitlist with what you make and where '
           'it is published; cohorts are invited in order and we reply within one business day.']],
  'cta': 'Bring a script to the waitlist'},
 {'key': 'regulated-industries',
  'slug': 'for-regulated-industries',
  'name': 'Regulated industries',
  'title': 'For Regulated Industries: AI Your Reviewers Can Read | Runix',
  'description': 'How finance, legal and security teams use Runix: written data terms on Router, domain '
                 'rules for finance, legal and security data, and single-tenant serving.',
  'h1': ['Written answers', 'for the review that never ends'],
  'short_sub': 'Contract under US or Hong Kong entities with zero-training terms, fail-closed PII masking and single-tenant VPC model serving.',
  'sub': 'For finance, legal and security teams that have to answer a reviewer before anything carries '
         'traffic. Runix Router puts the data terms, the contracting entity and the service level in '
         'writing. Runix Data applies domain rules for finance, legal and cybersecurity data. Runix Models '
         'serves a model single-tenant, in your cloud account, trained on your data and nothing else.',
  'situation': [['Where do the prompts go?',
                 'The first question in every review, and the one most teams cannot answer hop by hop. A '
                 "vendor's answer has to name the entity, the data terms and what is retained, in a document "
                 'the reviewer can file, not a slide.'],
                ['Data with rules of its own',
                 'Filings, contracts and vulnerability records each have a definition of clean that a '
                 'general-purpose pipeline does not know. Personal data has to be found and masked before '
                 'anything reaches a model, and a record that cannot be cleared has to be held back rather '
                 'than passed through.'],
                ['A shared model is a shared tenant',
                 'Fine-tuning on internal data raises the question of where the weights live and who else is '
                 'served from the same deployment. The honest answer has to be in the contract, before '
                 'training starts.']],
  'stack': [['router',
             'One OpenAI-compatible endpoint with central key custody and, per key, quotas, rate limits and '
             'allowed models. The data terms are written: content is processed to serve the request and '
             'never used for training, operational metadata is kept for billing and support, and a request '
             'id comes back on every response.'],
            ['data',
             'Domain data for finance, legal and cybersecurity, each with its own rules and the public '
             'standards they follow. Every record carries its provenance and licence; personal data is '
             'masked before a training set and detection fails closed; evaluation is split from training by '
             'source.'],
            ['models',
             'Fine-tuning of open-weight models, licence checked first, served dedicated and single-tenant '
             'behind an OpenAI-compatible API, in your cloud account or on capacity arranged per engagement. '
             'Your data trains and evaluates the model you commission, and nothing else; weights and access '
             'are set in the contract before training starts.']],
  'path': [['Bring the review to the intake',
            'Send what you are building, the expected volume and what the reviewers will ask for: the MSA '
            'and DPA, availability requirements, where data may travel. We reply within one business day and '
            'say plainly what we can commit to.'],
           ['Evaluate Router before paying',
            'Router accounts are set up after a short intake, with evaluation credits issued on request and '
            'no card required. Transport is TLS with the obsolete versions refused, and every response '
            'carries a request id.'],
           ['Scope Data and Models per engagement',
            'Data engagements are quoted per project or by volume before any work starts, with the checks '
            'each record has to pass written into the plan. Models engagements are quoted after scoping and '
            'before training, with weights, access and serving set in the contract.']],
  'writing': [['Data terms',
               'Content sent through Runix Router is processed to serve the request and never used for '
               'training, and operational metadata is kept for billing and support. The data you give Runix '
               'Models trains and evaluates the model you commission, and nothing else.'],
              ['Contracting and billing',
               'The contracting entity is Runix AI Inc (US) or Runix Cloud Limited (Hong Kong), as specified on your order form; an MSA and a DPA are available on request. Billing '
               'is usage-based in USD, itemised, on a prepaid balance or by invoice.'],
              ['What is not claimed',
               'No uptime figure is published; service levels are agreed per account in the order form, and '
                'failover between providers is set up per account where it is needed. Where your procurement '
                'requires a guarantee, say so in the first message and we will say plainly what we can commit to.']],
  'reading': ['where-your-prompts-actually-go', 'ai-vendor-data-questions', 'llm-gateway-security-review',
              'llm-data-residency-and-gateway-guardrails', 'enterprise-llm-gateways-compared',
              'dual-entity-enterprise-ai-procurement'],
  'faq': [['Can we sign an MSA and a DPA?',
           'Yes, on request. Contracting is available with Runix AI Inc (US) or Runix Cloud Limited (Hong Kong), and the documents are reviewed per '
           'engagement.'],
          ['Is there a service level agreement?',
           'Per account, in the order form. No uptime figure is published, because a number on a page has '
            'no contract behind it; Reliability describes what Router does when a provider fails.'],
          ['Is our data used to train anything?',
           'Content sent through Runix Router is never used for training. With Runix Models, your data '
           'trains and evaluates the model you commission, and nothing else; weights and access are fixed in '
           'the contract before training starts.']],
  'cta': "Bring your reviewers' questions to the intake"},
 {'key': 'research-labs',
  'slug': 'for-research-labs',
  'name': 'Research labs',
  'title': 'For Research Labs: Storage, Data and Models | Runix',
  'description': 'How AI for Science and embodied AI groups use Runix FS for datasets in buckets, Runix Data '
                 'for antibody, protein and embodied AI data, and Runix Models.',
  'h1': ['Datasets in the bucket,', 'GPUs that stop waiting'],
  'short_sub': 'Mount S3 buckets as cached POSIX paths for GPUs, curate biological and robotics records with provenance, and tune open-weight models.',
  'sub': 'For AI for Science and embodied AI groups with datasets in object storage and records that need '
         'domain judgement before a model learns from them. Runix FS mounts the bucket as a file system, '
         'cached in front of the GPUs. Runix Data applies its rules for antibody, protein and embodied AI '
         'records. Runix Models tunes and serves open-weight models.',
  'situation': [['The data is in a bucket, the job wants files',
                 'Sequence files, trajectories and sensor recordings sit in object storage because that is '
                 'where they fit. Training code wants a path, and each framework brings its own client for '
                 'the same bucket, so the GPUs wait while the data arrives.'],
                ['Records where a bad merge changes the answer',
                 'Antibody and protein records come from sources that disagree on identifiers, numbering and '
                 'format. Merging them carelessly changes the science, not just the formatting, and a '
                 'near-duplicate on both sides of a split inflates an evaluation.'],
                ['A tuned model with no baseline and no home',
                 "A model tuned on the group's data has to be compared with the model the group runs today, "
                 'on a held-out set, before anyone trusts it. It then needs somewhere to run that is not a '
                 'shared endpoint, with the licence on the base model checked first.']],
  'stack': [['fs',
             'An AI-native file system over the S3-compatible bucket where the datasets live: FUSE mount, '
             'Hadoop-compatible client, Java, Python and Rust SDKs, and a Kubernetes CSI driver, with '
             'memory, SSD and HDD cache tiers on the workers and metadata replicated with Raft. Built on '
             'Curvine, Apache-licensed and a CNCF Sandbox project; it runs in your own cloud account.'],
            ['data',
             'Domain data with its own rules for AI for Science, where the work is limited to biological '
             'data, antibody and protein records, and for embodied AI. Every record carries its provenance '
             'and licence, evaluation is split from training by source, and each delivery comes with a '
             'quality report.'],
            ['models',
             'Supervised fine-tuning, LoRA and QLoRA, and DPO on open-weight families whose licences permit '
             'your use, evaluated on a held-out set against the model you run today. Served dedicated and '
             'single-tenant, in your cloud account or on capacity arranged per engagement.']],
  'path': [['Tell us about the data',
            'Where it lives, roughly how big it is and what reads it, plus a sample of the records and what '
            'the model has to do with them. We reply within one business day.'],
           ['Get a scoped plan and a quote',
            'Runix FS is sized and deployed with you in your own AWS, Google Cloud or Azure account and '
            'quoted per deployment. Data is quoted per project or by volume and Models per engagement, both '
            'before any work starts.'],
           ['Mount, train, evaluate',
            'The bucket keeps its layout and stays independently readable, so nothing is migrated. Training '
            'and evaluation sets are split by source, and the tuned model is measured against the one you '
            'run today before it is served.']],
  'writing': [['Data use',
               'The data you provide to Runix Models trains and evaluates the model you commission, and '
               'nothing else. Inputs to Runix Data are data you provide or have the rights to use, or public '
               'sources whose licences permit your use.'],
              ['Where it runs',
               'Runix FS runs in your AWS, Google Cloud or Azure account, supported under contract with '
               'Runix AI Inc (US) or Runix Cloud Limited (Hong Kong). Model serving is single-tenant, in your cloud account or on capacity arranged '
               'per engagement; an MSA and a DPA are available on request.'],
              ['Statuses, literally',
               'Runix FS is in early access, per deployment; Runix Data and Runix Models are in early '
               "access, by engagement. Performance figures on the FS page are the Curvine project's own "
               'measurements, labelled as such, not a Runix service level.']],
  'reading': ['introducing-runix-fs', 'ai-data-pipelines', 'rebuild-ai-unix',
              'synthetic-data-for-llm-training-verification-and-collapse', 'why-five-layers',
              'keeping-gpus-fed-data-loading-bottleneck'],
  'faq': [['Do we have to move the data out of the bucket?',
           'No. Paths map one-to-one to object keys, and the bucket keeps its layout and stays independently '
           'readable. In cache mode the bucket is the source of truth and writes pass through; in '
           'file-system mode operations complete in the cluster and then sync to the bucket.'],
          ['Which scientific data do you handle?',
           'Within AI for Science, biological data: antibody and protein records. Embodied AI is a separate '
           'domain with its own rules. We publish our biological data methodology in the open AI for Science course on ai4s.runixcloud.io. For anything else, describe the data and we will say plainly whether '
           'we have the judgement for it.'],
          ['Can the tuned model run on our own cluster?',
           'Serving is dedicated and single-tenant, in your cloud account or on capacity arranged per '
           'engagement, behind an OpenAI-compatible API. Weights and access are set in the engagement '
           'contract before training starts.']],
  'cta': 'Tell us where the data lives'}]

AGENTS_HUB = {'title': 'Domain Agents: Code, Science, Robotics, Enterprise | Runix',
 'description': 'Layer 05 of the Runix stack: domain agent product designs for Code, AI for Science, Robotics, Industry, Finance and Legal, all waitlist open.',
 'h1': ['Six domain agents,', 'designed on one stack'],
 'sub': 'Layer 05 brings the stack directly into vertical product design: Runix Code, Runix Science (AI for Science), Runix Robotics (Embodied AI), Runix Industry, Runix Finance and Runix Legal — alongside Runix Comic for serialised media. Every domain agent opens via waitlist and composes the unified Gateway, Model, Data and Infrastructure layers beneath it.',
 'definition': [['Domain-native product design',
                 'Each agent is designed around the real artefacts of its profession: repository diffs and test containers for Code, protein sequences and patent corpora for Science, sensor trajectories for Robotics, plant telemetry for Industry, filings for Finance and clauses for Legal.'],
                ['Shared harness, strict review gates',
                 'Every agent runs inside a domain harness that manages multi-step tool execution, memory, sandbox isolation and token caps — stopping at a reviewable checkpoint before any external action commits.'],
                ['Powered by the lower four layers',
                 'Layer 04 Router aggregates model, agent, sandbox and data traffic; Layer 03 Models serves cloud, self-hosted (DeepSeek, Qwen, Llama) and edge weights; Layer 02 Data supplies domain lakes and pipelines; Layer 01 Infra runs Runix FS, Runix Sandbox and Multi-FS.']],
 'suite': [{'key': 'engineering',
            'name': 'Runix Code',
            'domain': 'Software Engineering',
            'href': '/code',
            'cta': 'Explore Runix Code',
            'subject': 'Runix%20Code%20waitlist',
            'summary': 'Repository-grounded coding agent for engineering teams: multi-file implementation, refactoring and containerised test verification where every edit lands as a reviewable diff with seat controls and per-developer token attribution.',
            'specs': ['Grounded in repo idioms & test suites', 'Isolated Layer 01 Sandbox verification', 'Reviewable diffs & per-seat spend caps']},
           {'key': 'science',
            'name': 'Runix Science',
            'domain': 'AI for Science',
            'href': '/ai-for-science-data',
            'cta': 'AI for Science data rules',
            'subject': 'Runix%20Science%20waitlist',
            'summary': 'Scientific research agent built for biological and patent-heavy R&D: antibody and protein sequence analysis, patent prior-art synthesis, assay pipeline execution and provenance-cited research briefs over Runix FS buckets — grounded in the data rules taught in the open AI for Science course on ai4s.runixcloud.io.',
            'specs': ['Antibody, protein & patent corpora', 'Verifiable literature & sequence citations', 'Direct S3/POSIX mounts via Runix FS']},
           {'key': 'robotics',
            'name': 'Runix Robotics',
            'domain': 'Embodied AI & Robotics',
            'href': '/embodied-ai-data',
            'cta': 'Embodied AI data rules',
            'subject': 'Runix%20Robotics%20waitlist',
            'summary': 'Embodied intelligence agent spanning trajectory curation, simulation evaluation loops, policy regression checks and edge-model deployment for robotics teams working with multimodal sensor streams.',
            'specs': ['Multimodal trajectory & episode curation', 'Edge small-model distillation & eval', 'High-throughput cache over object stores']},
           {'key': 'industry',
            'name': 'Runix Industry',
            'domain': 'Industrial & Manufacturing',
            'href': '/solutions',
            'cta': 'Enterprise solutions',
            'subject': 'Runix%20Industry%20waitlist',
            'summary': 'Industrial operations agent built for manufacturing and supply-chain workflows: equipment telemetry anomaly triage, technical SOP and CAD/spec extraction, quality inspection loops and human-gated maintenance actions.',
            'specs': ['SOP, spec & telemetry structuring', 'Self-hosted VPC / edge deployment ready', 'Human-in-the-loop action approvals']},
           {'key': 'finance',
            'name': 'Runix Finance',
            'domain': 'Finance & Quantitative Ops',
            'href': '/finance-data',
            'cta': 'Finance data rules',
            'subject': 'Runix%20Finance%20waitlist',
            'summary': 'Financial analysis and compliance workflow agent grounded in structured filings, disclosures and numeric reconciliation — enforcing strict citation trails, period alignment and fail-closed PII boundaries.',
            'specs': ['Filing & table numeric reconciliation', 'Source-cited audit trails per output', 'Dedicated single-tenant serving option']},
           {'key': 'legal',
            'name': 'Runix Legal',
            'domain': 'Legal & Contract Review',
            'href': '/legal-data',
            'cta': 'Legal data rules',
            'subject': 'Runix%20Legal%20waitlist',
            'summary': 'Legal research and contract review agent built around clause comparison, jurisdictional citation integrity, redline diffs and strict zero-training data terms backed by written MSA and DPA.',
            'specs': ['Jurisdiction & effective-date awareness', 'Redline diffs with clause provenance', 'Zero training on client documents']}],
 'media': {'key': 'media',
           'name': 'Runix Comic',
           'domain': 'Media & Comic Drama',
           'href': '/comic',
           'cta': 'Explore Runix Comic',
           'subject': 'Runix%20Comic%20waitlist',
           'summary': 'Alongside our enterprise and scientific domain agents, Runix Comic is our studio agent for serialised comic dramas, covering scripts, consistent character sheets, storyboards, motion, voice, subtitles and multi-platform cuts. Waitlist open.'},
 'stack_map': [('05', 'Agents & Product Design', 'Six core domain agents (Code, Science, Robotics, Industry, Finance, Legal) plus Comic, all waitlist open, with reviewable outputs and domain harnesses.'),
               ('04', 'Gateway (Router & Bench)', 'Unified aggregation gateway for models, agents, sandboxes and data flows (Runix Router & Data Gateway), plus external verification via Runix Bench.'),
               ('03', 'Models (Runix Models)', 'Three tiers under one interface: cloud foundation models, self-hosted open weights (DeepSeek, Qwen, Llama) and compact edge/small models.'),
               ('02', 'Data (Data, Lake & Pipeline)', 'Multi-domain corpora (code, patents, proteins, finance, legal, cybersecurity, embodied AI), AI data lake, six-stage pipeline and fail-closed security.'),
               ('01', 'Infrastructure (FS, Sandbox & Multi-FS)', 'High-performance cached POSIX file system (Runix FS), isolated execution sandboxes (Runix Sandbox) and multi-filesystem federation (Runix Multi-FS).')],
 'principles': [['Reviewable by default',
                 'Every agent outputs an inspectable artefact — a diff, a cited brief, a reconciled table or a redline — so domain experts approve before side effects ship.'],
                ['Grounded in real domain data',
                 'Each agent inherits the domain cleaning, deduplication and verification rules maintained in Layer 02 Data rather than prompting a generic chat wrapper.'],
                ['Unified cost & sandbox governance',
                 'Routing through Layer 04 Router gives every agent per-key token caps, sandbox execution policies, failover and itemised USD cost attribution.'],
                ['Written enterprise data terms',
                 'Prompts and outputs are never used to train third-party models. Contracting is available via Runix AI Inc (US) or Runix Cloud Limited (Hong Kong) with MSA and DPA on request.']],
 'faq': [['How do we get access to the Agents layer?',
          'Every agent in Layer 05 is waitlist open. Send your target domain, workload and team size and we invite cohorts in order, replying within one business day.'],
         ['Do we need the whole five-layer stack to use an agent?',
          'No. Each layer works independently. Teams can start with Runix Router, Runix Models, Runix Data or Runix FS today and adopt Layer 05 agents as waitlist cohorts open.'],
         ['Why are no separate agent subdomains listed?',
          'We only list active production hosts on the stack map. Waitlist-open domain agents stay consolidated under runixcloud.io/agents and their cohort onboarding workspace.']]}

ROADMAP = {'title': 'Runix Roadmap: What Is Live and What Comes Next | Runix',
 'description': 'The literal status of every Runix product: available, early access, waitlist open '
                'or in development, what general availability adds and how order is set.',
 'h1': ['Where Runix is,', 'and what comes next'],
 'sub': 'Eight core products across five layers, at clear stages matching the home AI OS canvas: '
        'Open Access (Router and Bench are available today); Early Access (Models, Data and FS); '
        'Whitelist (Layer 05 domain agents are waitlist open and Pipeline is in development with design partners); '
        'and OS Blueprint (planned architectural extensions, not yet shipped).',
 'now': 'Available means a production service, with the account opened by our team rather than by a signup '
        'form: Runix Router is available. Early access means a product you can use today, set up by the team '
        'rather than bought off a shelf. '
        'There is no self-serve signup: accounts and keys are issued after a short intake, and a reply comes '
        'within one business day. You evaluate before you pay: Runix Router issues evaluation credits on '
        'request with no card required, and Runix FS, Runix Data and Runix Models are scoped per engagement, '
        'with the plan and the price agreed before any work starts. Service levels are agreed per account in '
        'the order form; if your procurement needs a guarantee, say so in the first message and we will say '
        'plainly what we can commit to.',
 'building': 'In development means the product page describes what is being built, not a shipped product. '
             'Runix Code and Runix Comic are built with waitlist cohorts, invited in order, who get access '
             'as capabilities land and whose feedback sets the order of what comes next. Runix Pipeline is '
             'built with design partners, the teams whose data runs through its stages first. None of the '
             'three is generally available, and nothing on their pages is a promise of a date.',
 'ga': [['A complete API reference',
         'A complete API reference ships with general availability; until then, onboarded teams get '
         'documentation and support directly from the engineers.'],
        ['A published service level for Router',
         'A service level for Runix Router is published at general availability, with a contract behind it; '
         'until then, service levels are agreed per account in the order form.'],
        ['Self-serve signup and checkout',
         'Self-serve signup and checkout arrive with general availability; until then accounts are opened by '
          'the team, and keys are created in the console.']],
 'principles': [['Statuses are literal',
                 'Available, early access and in development mean the same thing on every page of the site, and none of '
                 'them is aspirational. A product changes status when the thing changes, not when the copy '
                 'does.'],
                ['No dates are published',
                 'A date on a roadmap page is a promise the engineering has not made yet. The site says what '
                 'is running, what is being built and what general availability adds, and leaves the '
                 'calendar out.'],
                ['Cohorts set the order',
                 'Waitlist cohorts and design partners decide what lands next by what they run into. The '
                 'order follows their traffic and their data, not a launch plan.']],
 'status_line': {'available': 'a production service today, with the account opened by our team and service '
                               'levels agreed in the order form',
                 'early access': 'a team can be onboarded today, set up by us after a short intake, with '
                                 'evaluation or scoping before any payment',
                 'waitlist open': 'cohort waitlist open for early onboarding; product design and workflows are '
                                  'shaped directly with admitted teams',
                 'in development': 'built with design partners beneath Runix Data; not sold standalone yet'},
 'ga_lede': 'General availability is a state, not a date. On this site it means these three things exist.',
 'products': {'bench': ('Available as open source. Eleven endpoints are registered and one is measured live so '
                       'far; every raw result is public, and the self-test runs against any OpenAI-compatible '
                       'gateway with your own key.',
                       'Next: more endpoints and probe regions, as the methodology adds them; nothing is dated.'),
              'code': ('Waitlist open. Cohorts are invited in order and get access as capabilities land; the '
                       'rollout guide describes seats, policies and the review-gated workflow.',
                       "Each cohort's feedback sets the order of what lands next. Team plans are set out on "
                       'the Code plans page as the shape of a future quote, not a current offer.'),
              'comic': ('Waitlist open. Cohorts start from a real script; the workflow guide says what you '
                        'bring and what the studio generates at each of the three stages.',
                        'Stages land in order: pre-production, production, publishing. What cohorts run into '
                        'shapes what lands next.'),
              'router': ('Available. Accounts opened by our team within one business day; evaluation '
                         'credits on request with no card; one OpenAI-compatible endpoint, per-key quotas and '
                         "allowlists, a log of every request with its cost, every model at its vendor's public "
                         'list price.',
                         'General availability adds a complete API reference, a published service level with '
                         'a contract behind it, and self-serve signup and checkout.'),
              'models': ('By engagement. Base model, method, data, baseline and serving are agreed in '
                         'writing before any training starts; the tuned model is evaluated against the one '
                         'you run today.',
                         'The engagement guide on the product page is the current process. A productised '
                         'offer is not announced; engagements set what repeats.'),
              'data': ('By engagement. Six domains, code as the focus; a sample and a target task come in, a '
                       'scoped plan and a quote go back before any work starts; every delivery carries '
                       'provenance, licence and a quality report.',
                       'The six domain pages are built on public domain expertise today and are extended as '
                       'material is added. No dataset catalogue is announced.'),
              'pipeline': ('With design partners. The six stages run under every Runix Data engagement; the '
                           'engagement guide describes scoping, the stages and the quality report.',
                           'Pipeline is the tooling beneath Runix Data first. It is not sold on its own '
                           'today, and nothing on its page is a promise of when it will be.'),
              'fs': ('Deployed per customer. Sized and deployed with you in your own cloud account, built on '
                     'the open-source Curvine project; a quick start covers cluster, bucket, FUSE mount, CSI '
                     'and the cache.',
                     'An AWS Marketplace listing is in preparation. Early access continues as deployments '
                     "sized with you, in your account; the published figures stay the project's, not a Runix "
                     'service level.')},
 'shipped': [('July 8, 2026',
              'Runix announced; the gateway, now Runix Router, enters early access.',
              '/blog/introducing-runix', 'Introducing Runix'),
             ('August 2, 2026',
              'Documentation for every product: the Router quickstart with streaming, failover semantics and '
              'the error envelope with request ids.',
              '/docs/', 'The docs'),
             ('September 29, 2026',
              'Runix FS enters early access, built on the open-source Curvine project; the Security page is '
              'updated.',
              '/blog/introducing-runix-fs', 'Introducing Runix FS'),
             ('September 30, 2026',
              'Runix Models and Runix Data enter early access; the Router models catalogue at public list '
              'prices; the stack is drawn in five layers under the mission Rebuild AI Unix.',
              '/blog/rebuild-ai-unix', 'Rebuild AI Unix'),
             ('October 7, 2026',
              'Solutions by team, the Agents layer by domain, this roadmap, and the blog grouped by layer.',
              '/solutions', 'Solutions by team'),
             ('October 30, 2026',
              'Runix Router moves from early access to available, at router.runixcloud.io: the console and '
              'the API on one host.',
              '/router', 'Runix Router'),
             ('November 27, 2026',
              'Runix Bench joins the Gateway layer: the open LLM gateway benchmark, a public method with '
              'scheduled probes and a self-test for any gateway.',
              '/bench', 'Runix Bench')],
 'faq': [('When will a product be generally available?',
          'No date is published for any product. The site states the status a product has reached and what '
          'general availability adds; a status changes when the thing changes.'),
         ('Can we use a product that is in development?',
          'Through its waitlist or as a design partner, in cohorts invited in order. Access arrives as '
          'capabilities land, and the product page says what is being built rather than what is finished.'),
         ('Does early access mean beta?',
          'It means set up by the team rather than bought off a shelf: a short intake, evaluation or scoping '
          'before any payment, and no published service level. The failover mechanism is documented instead '
          'of a number.')]}
