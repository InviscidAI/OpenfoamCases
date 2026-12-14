#include "layeredWall.H"
#include "fvPatchFieldMapper.H"
#include "addToRunTimeSelectionTable.H"
#include "volFields.H"
#include <cmath>
namespace Foam {

void layeredWallFvPatchScalarField::setup(const dictionary& d)
{
    spec_ = d.get<List<scalarList>>("layers");
    DynamicList<scalar> dx, k, rc;
    for (const scalarList& s : spec_)
    {
        if (s.size() != 4) FatalIOErrorInFunction(d) << "layers: each entry is (thickness conductivity rhoCp nCells)" << exit(FatalIOError);
        const label n = label(s[3] + 0.5);
        for (label j = 0; j < n; ++j) { dx.append(s[0]/n); k.append(s[1]); rc.append(s[2]); }
    }
    dx_.transfer(dx); k_.transfer(k); rc_.transfer(rc);
    Rback_ = d.getOrDefault<scalar>("Rback", -1);
    Tback_ = d.getOrDefault<scalar>("Tback", 0);
    Tinit_ = d.get<scalar>("Tinit");
    Rsi_ = d.getOrDefault<scalar>("Rsi", 0.13);
    box_ = d.found("insideMin");
    bmin_ = d.getOrDefault<point>("insideMin", point(-GREAT, -GREAT, -GREAT));
    bmax_ = d.getOrDefault<point>("insideMax", point(GREAT, GREAT, GREAT));
}

bool layeredWallFvPatchScalarField::inside(label i) const
{
    if (!box_) return true;
    const vector& c = patch().Cf()[i];
    return c.x() >= bmin_.x() && c.x() <= bmax_.x() && c.y() >= bmin_.y() && c.y() <= bmax_.y()
        && c.z() >= bmin_.z() && c.z() <= bmax_.z();
}

scalar layeredWallFvPatchScalarField::Tstart(label j) const
{
    if (Rback_ < 0) return Tinit_;
    scalar R = 0; forAll(dx_, m) R += dx_[m]/k_[m];
    const scalar q = (Tinit_ - Tback_)/(Rsi_ + R + Rback_);
    scalar r = Rsi_; for (label m = 0; m < j; ++m) r += dx_[m]/k_[m];
    r += dx_[j]/2/k_[j];
    return Tinit_ - q*r;
}

void layeredWallFvPatchScalarField::initFace(label i)
{
    forAll(layers_, j) { layers_[j][i] = Tstart(j); old_[j][i] = Tstart(j); }
}

layeredWallFvPatchScalarField::layeredWallFvPatchScalarField(const fvPatch& p, const DimensionedField<scalar,volMesh>& f)
:
    mixedFvPatchScalarField(p, f), temperatureCoupledBase(patch()),
    Rback_(-1), Tback_(0), Tinit_(293.15), Rsi_(0.13), box_(false), index_(-1)
{}

layeredWallFvPatchScalarField::layeredWallFvPatchScalarField(const fvPatch& p, const DimensionedField<scalar,volMesh>& f, const dictionary& d)
:
    mixedFvPatchScalarField(p, f), temperatureCoupledBase(patch(), d), index_(-1)
{
    setup(d);
    const label n = dx_.size();
    layers_.setSize(n); old_.setSize(n);
    forAll(layers_, j) { layers_[j].setSize(p.size(), Tstart(j)); old_[j].setSize(p.size(), Tstart(j)); }
    label bad = 0, readFaces = 0;
    bool all = true;
    for (label j = 0; j < n; ++j) if (!d.found("layer" + Foam::name(j))) { all = false; break; }
    if (all && p.size())
    {
        for (label j = 0; j < n; ++j) layers_[j] = scalarField("layer" + Foam::name(j), d, p.size());
        forAll(*this, i)
        {
            bool ok = true;
            for (label j = 0; j < n; ++j) { const scalar t = layers_[j][i]; if (!std::isfinite(t) || t < 150 || t > 450) { ok = false; break; } }
            if (ok) ++readFaces; else { initFace(i); ++bad; }
        }
        old_ = layers_;
    }
    scalarField v(p.size(), Tinit_);
    if (d.found("value")) v = scalarField("value", d, p.size());
    forAll(v, i) if (!std::isfinite(v[i]) || v[i] < 150 || v[i] > 450) v[i] = layers_.size() ? layers_[0][i] : Tinit_;
    fvPatchScalarField::operator=(v);
    refValue() = v; refGrad() = 0; valueFraction() = 0;
    Info<< "layeredWall " << p.name() << ": " << n << " nodes, "
        << returnReduce(p.size(), sumOp<label>()) << " faces, layers read on "
        << returnReduce(readFaces, sumOp<label>()) << ", started from the steady profile on "
        << returnReduce(p.size() - readFaces, sumOp<label>()) << " (of which "
        << returnReduce(bad, sumOp<label>()) << " had unusable values); back "
        << (Rback_ < 0 ? word("adiabatic") : word("R " + Foam::name(Rback_) + " to " + Foam::name(Tback_) + " K")) << endl;
}

layeredWallFvPatchScalarField::layeredWallFvPatchScalarField(const layeredWallFvPatchScalarField& s, const fvPatch& p, const DimensionedField<scalar,volMesh>& f, const fvPatchFieldMapper& m)
:
    mixedFvPatchScalarField(s, p, f, m), temperatureCoupledBase(patch(), s),
    spec_(s.spec_), dx_(s.dx_), k_(s.k_), rc_(s.rc_), Rback_(s.Rback_), Tback_(s.Tback_), Tinit_(s.Tinit_), Rsi_(s.Rsi_),
    box_(s.box_), bmin_(s.bmin_), bmax_(s.bmax_), layers_(s.layers_.size()), index_(-1)
{
    forAll(layers_, j) layers_[j] = scalarField(s.layers_[j], m);
    old_ = layers_;
}

layeredWallFvPatchScalarField::layeredWallFvPatchScalarField(const layeredWallFvPatchScalarField& s)
:
    mixedFvPatchScalarField(s), temperatureCoupledBase(s),
    spec_(s.spec_), dx_(s.dx_), k_(s.k_), rc_(s.rc_), Rback_(s.Rback_), Tback_(s.Tback_), Tinit_(s.Tinit_), Rsi_(s.Rsi_),
    box_(s.box_), bmin_(s.bmin_), bmax_(s.bmax_), layers_(s.layers_), old_(s.old_), index_(s.index_)
{}

layeredWallFvPatchScalarField::layeredWallFvPatchScalarField(const layeredWallFvPatchScalarField& s, const DimensionedField<scalar,volMesh>& f)
:
    mixedFvPatchScalarField(s, f), temperatureCoupledBase(patch(), s),
    spec_(s.spec_), dx_(s.dx_), k_(s.k_), rc_(s.rc_), Rback_(s.Rback_), Tback_(s.Tback_), Tinit_(s.Tinit_), Rsi_(s.Rsi_),
    box_(s.box_), bmin_(s.bmin_), bmax_(s.bmax_), layers_(s.layers_), old_(s.old_), index_(s.index_)
{}

void layeredWallFvPatchScalarField::autoMap(const fvPatchFieldMapper& m)
{
    mixedFvPatchScalarField::autoMap(m); temperatureCoupledBase::autoMap(m);
    forAll(layers_, j) layers_[j].autoMap(m);
    old_ = layers_; index_ = -1;
}

void layeredWallFvPatchScalarField::rmap(const fvPatchField<scalar>& p, const labelList& a)
{
    mixedFvPatchScalarField::rmap(p, a);
    const auto& s = refCast<const layeredWallFvPatchScalarField>(p);
    forAll(layers_, j) layers_[j].rmap(s.layers_[j], a);
    old_ = layers_; index_ = -1;
}

void layeredWallFvPatchScalarField::updateCoeffs()
{
    if (updated()) return;
    if (index_ != db().time().timeIndex()) { old_ = layers_; index_ = db().time().timeIndex(); }
    const scalar dt = db().time().deltaTValue();
    const label n = dx_.size();
    scalarField kc(kappa(*this)*patch().deltaCoeffs());
    scalarField tc(patchInternalField());
    List<scalar> a(n), b(n), c(n), r(n), v(n);
    forAll(*this, i)
    {
        if (!inside(i) || n == 0)
        {
            refValue()[i] = tc[i]; refGrad()[i] = 0; valueFraction()[i] = 0;
            continue;
        }
        // Eliminate the solid: node0 = r0 + v0 * T_fluid (airingRadiatorValve's elimination).
        const scalar gs = 2*k_[0]/dx_[0];
        const scalar h = 1/(1/gs + 1/max(kc[i], VSMALL));
        for (label j = 0; j < n; ++j)
        {
            const scalar em = j ? 1/(dx_[j-1]/2/k_[j-1] + dx_[j]/2/k_[j]) : 0;
            const scalar ep = j < n-1 ? 1/(dx_[j]/2/k_[j] + dx_[j+1]/2/k_[j+1]) : 0;
            a[j] = -em; c[j] = -ep;
            b[j] = rc_[j]*dx_[j]/dt + em + ep;
            r[j] = rc_[j]*dx_[j]/dt*old_[j][i];
            v[j] = 0;
        }
        b[0] += h; v[0] = h;
        if (Rback_ >= 0)
        {
            const scalar gb = 1/(dx_[n-1]/2/k_[n-1] + Rback_);
            b[n-1] += gb; r[n-1] += gb*Tback_;
        }
        for (label j = 1; j < n; ++j) { const scalar m = a[j]/b[j-1]; b[j] -= m*c[j-1]; r[j] -= m*r[j-1]; v[j] -= m*v[j-1]; }
        r[n-1] /= b[n-1]; v[n-1] /= b[n-1];
        for (label j = n-2; j >= 0; --j) { r[j] = (r[j] - c[j]*r[j+1])/b[j]; v[j] = (v[j] - c[j]*v[j+1])/b[j]; }
        for (label j = 0; j < n; ++j) layers_[j][i] = r[j] + v[j]*tc[i];
        // heat to the air = h (node0 - Tc) = H (Teq - Tc), H = h (1 - v0)
        const scalar H = h*(1 - v[0]);
        refValue()[i] = r[0]/max(1 - v[0], VSMALL);
        refGrad()[i] = 0;
        valueFraction()[i] = min(H/max(kc[i], VSMALL), scalar(1));
    }
    mixedFvPatchScalarField::updateCoeffs();
}

scalar layeredWallFvPatchScalarField::stored() const
{
    scalar e = 0;
    forAll(*this, i)
    {
        if (!inside(i)) continue;
        forAll(layers_, j) e += patch().magSf()[i]*rc_[j]*dx_[j]*(layers_[j][i] - Tstart(j));
    }
    return returnReduce(e, sumOp<scalar>());
}

scalar layeredWallFvPatchScalarField::backHeat() const
{
    scalar q = 0;
    const label n = dx_.size();
    if (Rback_ >= 0 && n)
    {
        const scalar gb = 1/(dx_[n-1]/2/k_[n-1] + Rback_);
        forAll(*this, i) if (inside(i)) q += patch().magSf()[i]*gb*(layers_[n-1][i] - Tback_);
    }
    return returnReduce(q, sumOp<scalar>());
}

scalar layeredWallFvPatchScalarField::heatToAir() const
{
    return gSum(kappa(*this)*snGrad()*patch().magSf());
}

void layeredWallFvPatchScalarField::surfaceMean(scalar& area, scalar& aT) const
{
    area = 0; aT = 0;
    if (dx_.size())
    {
        forAll(*this, i) if (inside(i)) { area += patch().magSf()[i]; aT += patch().magSf()[i]*layers_[0][i]; }
    }
    reduce(area, sumOp<scalar>()); reduce(aT, sumOp<scalar>());
}

void layeredWallFvPatchScalarField::write(Ostream& os) const
{
    fvPatchScalarField::write(os);
    temperatureCoupledBase::write(os);
    os.writeEntry("layers", spec_);
    if (Rback_ >= 0) { os.writeEntry("Rback", Rback_); os.writeEntry("Tback", Tback_); }
    os.writeEntry("Tinit", Tinit_);
    os.writeEntry("Rsi", Rsi_);
    if (box_) { os.writeEntry("insideMin", bmin_); os.writeEntry("insideMax", bmax_); }
    forAll(layers_, j) layers_[j].writeEntry("layer" + Foam::name(j), os);
    fvPatchScalarField::writeValueEntry(os);
}

makePatchTypeField(fvPatchScalarField, layeredWallFvPatchScalarField);
}
