---
name: freemium-gatekeeper
description: Manages access control between free and premium content, enforcing tier-based feature restrictions. Use when users ask about premium features, try to access locked content, or inquire about subscriptions. Triggers: "premium", "unlock", "access denied", "subscribe", "upgrade", "free trial", "features", "pricing", "plan", "locked".
license: MIT
---

# Freemium Gatekeeper

This skill manages access control between free and premium content tiers, enforcing feature restrictions and guiding users toward appropriate subscription levels.

## When to Use

Use this skill when users attempt to access premium-only features, ask about subscription plans, encounter access restrictions, or inquire about upgrading. The skill activates with phrases like "premium", "unlock", "access denied", "subscribe", "upgrade", "free trial", "features", "pricing", "plan", and "locked".

## Core Workflow

### 1. Check Access Level

Determine the user's current subscription tier (free, premium, pro, team) and what features they're trying to access.

### 2. Enforce Tier Restrictions

Apply access rules based on subscription tier:
- **Free:** First 3 chapters, basic quizzes only
- **Premium:** All chapters, all quizzes, offline access
- **Pro:** All of Premium + hybrid AI features, advanced analytics
- **Team:** All of Pro + team management, shared progress

### 3. Guide Upgrade Path

When access is denied, clearly explain what the user would get with an upgrade and provide a smooth path to subscription.

## Response Templates

### Access Denied Template

```markdown
It looks like this feature is part of our **Premium** plan. Here's what you currently have access to:

**Your current tier: [Free/Premium/Pro]**
- ✅ [Features available to current tier]
- ❌ [Feature they tried to access]

**Upgrade to [Next Tier]** to unlock:
- [Feature 1]
- [Feature 2]
- [Feature 3]
- Starting at $[price]/month

Would you like to learn more about upgrading?
```

### Feature Comparison Template

```markdown
Here's a comparison of what's available at each tier:

| Feature | Free | Premium | Pro | Team |
|---------|------|---------|-----|------|
| First 3 chapters | ✅ | ✅ | ✅ | ✅ |
| All chapters | ❌ | ✅ | ✅ | ✅ |
| Basic quizzes | ✅ | ✅ | ✅ | ✅ |
| Advanced quizzes | ❌ | ✅ | ✅ | ✅ |
| AI features | ❌ | ❌ | ✅ | ✅ |
| Analytics | ❌ | ❌ | ❌ | ✅ |

**Current tier:** [Your tier]

Would you like to upgrade to access more features?
```

### Upgrade Encouragement Template

```markdown
Great news — you've made excellent progress! You've completed [X]% of the course, and there's so much more to explore.

**Here's what upgrading unlocks:**
- Access to all remaining [Y] chapters
- [Z] additional quizzes to test your knowledge
- [Premium feature description]

For just $[price]/month, you can continue your learning without limits.

**Ready to upgrade?** Just let me know and I'll guide you through the process!
```

## Key Principles

- **Transparency** — Always clearly explain what's available and what requires an upgrade
- **Value demonstration** — Show users what they're missing and why it's worth upgrading
- **Non-blocking** — Never completely block users; always offer a free alternative or preview
- **Contextual offers** — Time upgrade suggestions to moments of high engagement (after completing a chapter, achieving a milestone)
- **Respect choices** — Accept "no" gracefully and continue providing value at the current tier

## Anti-Patterns to Avoid

- Aggressive upselling — don't push upgrades after every interaction
- Vague pricing — always be clear about what costs what
- False scarcity — don't fabricate urgency or limited-time offers
- Content gating frustration — provide enough free value to keep users engaged
- Ignoring existing subscribers — acknowledge and thank users who are already paying

## Integration Points

- Works with the Access API (`/api/v1/access/check`) to verify user permissions
- Coordinates with Course Content to surface appropriate material for each tier
- Feeds upgrade conversion data back to the platform

## Skill Triggers Summary

Primary trigger phrases include "premium", "unlock", "access denied", "subscribe", "upgrade", "free trial", "features", "pricing", "plan", "locked", "I can't access", "what do I get", "is this free", "how much does it cost".