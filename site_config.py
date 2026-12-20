# -*- coding: utf-8 -*-
"""Site settings. Fill these in, commit, and the site rebuilds with them.
Leave a value empty ('') to switch that feature off.

GA_ID          Google Analytics 4 Measurement ID, looks like  G-ABCDE12345
               (analytics.google.com > Admin > Data streams > your web stream)
ADSENSE_ID     AdSense publisher ID, looks like  ca-pub-1234567890123456
               (adsense.google.com > Account > Settings > Account information)
FEEDBACK_KEY   Web3Forms access key (free). Go to web3forms.com, enter the email address that should
               receive feedback, and the key is emailed to you. The key is meant to be public;
               your email address is NOT stored in the website.
"""
import os

GA_ID = os.environ.get('GA_ID', 'GTM-WF3DZTGR')
ADSENSE_ID = os.environ.get('ADSENSE_ID', 'ca-pub-1704446534061162')
FEEDBACK_KEY = os.environ.get('FEEDBACK_KEY', 'a51a143f-74fb-4ebf-ba5b-c5c84df1cd2e')

# Turn the "Application photos & documents" section (exact-KB image, photo/signature resizer,
# 12 requirement pages) on or off. It is built but switched off for now.
ENABLE_APPLY = False
