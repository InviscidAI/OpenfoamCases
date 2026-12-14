/* newYearDoors (4 Dec 2026): a room surface with heat capacity behind it, generalised from airingRadiatorValve's
   wallLayer (OpenfoamCases/cases/airingRadiatorValve/src/airingLoss, budget closed to 0.05% there).

   Each face carries an implicit 1-D conduction through its own layers, solved with the air every
   evaluation from the step's starting state (outer correctors do not advance it twice):

       layers ( (thickness conductivity rhoCp nCells) ... );   // from the room side inwards
       Rback  <m2K/W>;  Tback <K>;   // from the last layer's outer face to Tback (Rse included);
                                     // leave Rback out (or negative) for an adiabatic back
       Tinit  <K>;  Rsi <m2K/W>;     // the starting profile: steady between Tinit (room air) through
                                     // Rsi and Tback; uniform Tinit if the back is adiabatic
       insideMin (x y z); insideMax (x y z);   // optional: faces whose centres lie outside this box
                                     // are adiabatic and store nothing (a leaf's outdoor face)

   The room side is the CFD's own wall coupling (kappaEff to the first cell), as in airingRadiatorValve. Nodes sit at
   the centres of each layer's equal slices. Layer temperatures are written as layer0.. and read back
   on a restart; a face whose layers are missing, non-finite or outside 150-450 K (faces a subsetMesh
   exposes) starts from the steady profile, and the constructor says how many did.                */
#ifndef layeredWall_H
#define layeredWall_H
#include "mixedFvPatchFields.H"
#include "temperatureCoupledBase.H"
namespace Foam {
class layeredWallFvPatchScalarField : public mixedFvPatchScalarField, public temperatureCoupledBase {
    List<scalarList> spec_;
    scalarList dx_, k_, rc_;
    scalar Rback_, Tback_, Tinit_, Rsi_;
    bool box_;
    point bmin_, bmax_;
    List<scalarField> layers_, old_;
    label index_;
    void setup(const dictionary& d);
    void initFace(label i);
public:
    TypeName("layeredWall");
    layeredWallFvPatchScalarField(const fvPatch&,const DimensionedField<scalar,volMesh>&);
    layeredWallFvPatchScalarField(const fvPatch&,const DimensionedField<scalar,volMesh>&,const dictionary&);
    layeredWallFvPatchScalarField(const layeredWallFvPatchScalarField&,const fvPatch&,const DimensionedField<scalar,volMesh>&,const fvPatchFieldMapper&);
    layeredWallFvPatchScalarField(const layeredWallFvPatchScalarField&);
    layeredWallFvPatchScalarField(const layeredWallFvPatchScalarField&,const DimensionedField<scalar,volMesh>&);
    virtual tmp<fvPatchField<scalar>> clone() const { return fvPatchField<scalar>::Clone(*this); }
    virtual tmp<fvPatchField<scalar>> clone(const DimensionedField<scalar,volMesh>& f) const { return fvPatchField<scalar>::Clone(*this,f); }
    virtual void autoMap(const fvPatchFieldMapper&);
    virtual void rmap(const fvPatchField<scalar>&,const labelList&);
    virtual void updateCoeffs();
    virtual void write(Ostream&) const;
    label nNodes() const { return dx_.size(); }
    bool inside(label i) const;
    scalar Tstart(label j) const;
    // heat stored in the layers since each face's starting profile (J), whole patch, all processors
    scalar stored() const;
    // heat leaving through the backs to Tback (W, positive out), from the current layer state
    scalar backHeat() const;
    // heat from the surface into the air (W, positive into the air), from the current fields:
    // kappaEff snGrad(T), snGrad along the outward normal (into the wall), is the flux into the air
    scalar heatToAir() const;
    // area-weighted mean temperature of the first node over the inside faces, and that area
    void surfaceMean(scalar& area, scalar& aT) const;
};
}
#endif
