# Deployment Guide

This guide covers deploying different parts of the DIA project.

## CLI Deployment

### PyPI Publication (Future)

When ready to publish to PyPI:

```bash
cd cli

# Build distribution
python -m build

# Upload to PyPI
python -m twine upload dist/*
```

### GitHub Installation

Users can install directly from GitHub:

```bash
pipx install git+https://github.com/sylviesuite/dia.git#subdirectory=cli
```

## Web UI Deployment

### GitHub Pages

1. Build the UI:
   ```bash
   cd ui
   pnpm build
   ```

2. Configure GitHub Pages:
   - Go to repository Settings → Pages
   - Source: Deploy from a branch
   - Branch: `gh-pages` or `main`
   - Folder: `/ui/dist` or `/docs`

3. Push the built files to the appropriate location

### Vercel

1. Install Vercel CLI:
   ```bash
   npm i -g vercel
   ```

2. Deploy:
   ```bash
   cd ui
   vercel
   ```

3. Follow the prompts to configure your deployment

### Netlify

1. Build the project:
   ```bash
   cd ui
   pnpm build
   ```

2. Deploy via Netlify CLI:
   ```bash
   npm i -g netlify-cli
   netlify deploy --prod --dir=dist
   ```

Or use the Netlify web interface to deploy the `ui/dist` folder.

## Landing Page Deployment

The landing page (`site/index.html`) can be deployed to:

### GitHub Pages

1. Enable GitHub Pages in repository settings
2. Set source to `main` branch, `/site` folder
3. Access at `https://yourusername.github.io/dia/`

### Any Static Host

Simply upload `site/index.html` to any static hosting service:
- Netlify
- Vercel
- AWS S3 + CloudFront
- Cloudflare Pages

## Environment Variables

### CLI

Required:
- `ANTHROPIC_API_KEY` - Your Anthropic API key

Optional:
- `DEBUG` - Set to any value to enable debug mode

### UI

No environment variables required (uses mock generator in browser).

## Continuous Deployment

### GitHub Actions

The included `.github/workflows/ci.yml` runs:
- Python linting and tests
- UI build verification

To add deployment:

```yaml
- name: Deploy to GitHub Pages
  if: github.ref == 'refs/heads/main'
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./ui/dist
```

## Domain Configuration

### Custom Domain for Landing Page

1. Add a `CNAME` file to `site/` with your domain
2. Configure DNS:
   - Type: CNAME
   - Name: www (or @)
   - Value: yourusername.github.io

### Custom Domain for UI

Follow your hosting provider's documentation:
- [Vercel Custom Domains](https://vercel.com/docs/concepts/projects/custom-domains)
- [Netlify Custom Domains](https://docs.netlify.com/domains-https/custom-domains/)

## Security Considerations

### CLI

- Never commit API keys to the repository
- Use environment variables or secure secret management
- Consider implementing API key rotation

### UI

- The web UI uses a mock generator (no API calls)
- No sensitive data is stored or transmitted
- All processing happens client-side

## Monitoring

### CLI

Consider adding:
- Error tracking (Sentry)
- Usage analytics (optional, with user consent)
- Performance monitoring

### UI

Consider adding:
- Web analytics (Google Analytics, Plausible)
- Error tracking (Sentry)
- Performance monitoring (Web Vitals)

## Backup and Rollback

### PyPI

PyPI doesn't allow deleting versions. Test thoroughly before publishing.

### Web Deployments

Most platforms (Vercel, Netlify) support:
- Automatic rollback to previous deployments
- Preview deployments for PRs
- Environment-specific deployments

## Scaling Considerations

### CLI

- The CLI is stateless and scales naturally
- Consider rate limiting for API calls
- Monitor API usage and costs

### UI

- Static sites scale infinitely on CDNs
- No backend means no scaling concerns
- Consider CDN caching strategies

## Cost Optimization

### Anthropic API

- Implement caching for similar functions
- Use smaller models when appropriate
- Monitor token usage

### Hosting

- GitHub Pages: Free
- Vercel: Free tier available
- Netlify: Free tier available

## Maintenance

### Regular Updates

- Keep dependencies updated
- Monitor security advisories
- Update AI models as new versions release

### User Support

- Monitor GitHub issues
- Respond to bug reports
- Collect feature requests

## Checklist Before Launch

- [ ] All tests passing
- [ ] Documentation complete
- [ ] Examples working
- [ ] Security review done
- [ ] Performance tested
- [ ] Error handling robust
- [ ] Logging configured
- [ ] Analytics set up (optional)
- [ ] Domain configured
- [ ] SSL certificates active
- [ ] Backup strategy in place

## Post-Launch

1. Monitor error rates
2. Collect user feedback
3. Track usage metrics
4. Plan feature roadmap
5. Engage with community

## Support

For deployment issues:
- Check GitHub Issues
- Review documentation
- Contact maintainers
